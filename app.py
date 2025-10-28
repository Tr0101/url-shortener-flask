from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from datetime import datetime
import os

from config import Config
from models import db, URL, ClickEvent
from forms import ShortenForm
from utils import unique_code, expiry_from_choice, normalize_url, save_qr_image

def create_app():
    app = Flask(__name__, instance_relative_config=True, template_folder="templates", static_folder="static")
    app.config.from_object(Config)

    # Ensure instance folder exists
    try:
        os.makedirs(app.instance_path, exist_ok=True)
    except OSError:
        pass

    db.init_app(app)

    limiter = Limiter(get_remote_address, app=app, default_limits=[app.config.get("RATELIMIT_DEFAULT","50 per hour")])

    @app.cli.command("init-db")
    def init_db_cmd():
        """Initialize the database (tables)."""
        with app.app_context():
            db.create_all()
        print("✅ Database initialized.")

    @app.route("/", methods=["GET","POST"])
    @limiter.limit("10/minute")
    def index():
        form = ShortenForm()
        if form.validate_on_submit():
            original = normalize_url(form.original_url.data.strip())
            alias = form.custom_alias.data.strip() if form.custom_alias.data else None
            expires_at = expiry_from_choice(form.expires_in.data)

            # Check alias availability if provided
            if alias:
                if URL.query.filter_by(short_code=alias).first():
                    flash("Alias này bị trùng rồi, thử cái khác nha!", "danger")
                    return render_template("index.html", form=form)
                code = alias
                custom_alias = True
            else:
                code = unique_code()
                custom_alias = False

            new_url = URL(
                original_url=original,
                short_code=code,
                expires_at=expires_at,
                custom_alias=custom_alias,
                is_active=True
            )
            db.session.add(new_url)
            db.session.commit()

            # Generate QR
            short_full = f"{app.config['BASE_DOMAIN'].rstrip('/')}/{code}"
            save_qr_image(short_full, app.config['QR_FOLDER'], code)

            return redirect(url_for('result', code=code))

        return render_template("index.html", form=form)

    @app.route("/r/<code>")
    def result(code):
        url_obj = URL.query.filter_by(short_code=code).first_or_404()
        short_full = f"{app.config['BASE_DOMAIN'].rstrip('/')}/{code}"
        return render_template("result.html", url_obj=url_obj, short_full=short_full, code=code)

    @app.route("/<code>")
    def follow(code):
        url_obj = URL.query.filter_by(short_code=code).first()
        if not url_obj:
            flash("Không tìm thấy link này bạn ơi!", "warning")
            return redirect(url_for("index"))

        if not url_obj.is_active or url_obj.is_expired():
            flash("Link đã hết hạn hoặc bị vô hiệu hóa.", "warning")
            return redirect(url_for("index"))

        # Log click
        url_obj.clicks += 1
        ev = ClickEvent(
            url_id=url_obj.id,
            user_agent=request.headers.get("User-Agent"),
            referer=request.referrer,
            ip=request.headers.get("X-Forwarded-For", request.remote_addr)
        )
        db.session.add(ev)
        db.session.commit()

        return redirect(url_obj.original_url, code=302)

    @app.route("/dashboard")
    def dashboard():
        urls = URL.query.order_by(URL.created_at.desc()).all()
        # Prepare simple stats
        total_links = len(urls)
        total_clicks = sum(u.clicks for u in urls)
        active_links = sum(1 for u in urls if u.is_active and not u.is_expired())
        return render_template("dashboard.html", urls=urls, total_links=total_links, total_clicks=total_clicks, active_links=active_links)

    # ====== Simple JSON API ======
    @app.route("/api/shorten", methods=["POST"])
    @limiter.limit("5/minute")
    def api_shorten():
        data = request.get_json(silent=True) or {}
        original = data.get("url")
        alias = data.get("custom_alias")
        expires = str(data.get("expires_in", "never"))

        if not original:
            return jsonify({"ok": False, "error": "Missing 'url'"}), 400

        original = normalize_url(original)

        if alias:
            # Alias exists?
            if URL.query.filter_by(short_code=alias).first():
                return jsonify({"ok": False, "error": "Alias already taken"}), 409
            code = alias
            custom_alias = True
        else:
            code = unique_code()
            custom_alias = False

        url_obj = URL(
            original_url=original,
            short_code=code,
            expires_at=expiry_from_choice(expires),
            custom_alias=custom_alias,
            is_active=True
        )
        db.session.add(url_obj)
        db.session.commit()

        short_full = f"{Config.BASE_DOMAIN.rstrip('/')}/{code}"
        return jsonify({"ok": True, "short_url": short_full, "code": code})

    @app.route("/api/stats/<code>")
    def api_stats(code):
        url_obj = URL.query.filter_by(short_code=code).first()
        if not url_obj:
            return jsonify({"ok": False, "error": "Not found"}), 404
        return jsonify({
            "ok": True,
            "code": url_obj.short_code,
            "original_url": url_obj.original_url,
            "created_at": url_obj.created_at.isoformat(),
            "expires_at": url_obj.expires_at.isoformat() if url_obj.expires_at else None,
            "clicks": url_obj.clicks,
            "is_active": url_obj.is_active
        })

    with app.app_context():
        db.create_all()

    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
