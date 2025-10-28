from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, SelectField
from wtforms.validators import DataRequired, URL, Optional, Regexp, Length

class ShortenForm(FlaskForm):
    original_url = StringField(
        "Đường dẫn gốc",
        validators=[DataRequired(message="Nhập URL nha bạn ơi!"), URL(require_tld=True, message="URL chưa hợp lệ")]
    )
    custom_alias = StringField(
        "Alias (tùy chọn)",
        validators=[
            Optional(),
            Length(min=3, max=30, message="Alias từ 3 đến 30 ký tự"),
            Regexp(r"^[a-zA-Z0-9_-]+$", message="Alias chỉ gồm chữ, số, dấu gạch dưới/nhang")
        ]
    )
    expires_in = SelectField(
        "Thời hạn",
        choices=[("never","Không hết hạn"), ("7","7 ngày"), ("30","30 ngày")],
        default="never"
    )
    submit = SubmitField("Rút gọn liền!")
