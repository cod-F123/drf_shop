{% extends "mail_templated/base.tpl" %}

{% block subject %}
کد اعتبارسنجی
{% endblock %}

{% block html %}
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
    <meta charset="UTF-8">
    <style>
        /* استایل‌ها برای موتورهای رندر که از استایل داخلی پشتیبانی می‌کنند */
        .email-container {
            width: 100%;
            max-width: 500px;
            margin: 0 auto;
            background-color: #ffffff;
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 4px 12px rgba(0,0,0,0.05);
        }
        .content-padding {
            padding: 40px;
            text-align: center;
        }
        .otp-box {
            background-color: #f8f9fa;
            border: 1px dashed #dee2e6;
            border-radius: 8px;
            padding: 20px;
            margin: 30px 0;
        }
        .otp-code {
            font-size: 36px;
            font-weight: bold;
            color: #007bff;
            letter-spacing: 8px;
        }
        .footer {
            background-color: #fafafa;
            padding: 20px;
            text-align: center;
            font-size: 12px;
            color: #aaaaaa;
            border-top: 1px solid #eeeeee;
        }
    </style>
</head>
<body style="margin: 0; padding: 0; background-color: #f4f4f7; font-family: Tahoma, Arial, sans-serif; direction: rtl;">
    <table width="100%" border="0" cellspacing="0" cellpadding="0" style="background-color: #f4f4f7; padding: 40px 0;">
        <tr>
            <td align="center">
                <div class="email-container">
                    
                    <!-- Header -->
                    <div style="padding: 30px 0 10px 0; text-align: center;">
                        <h1 style="margin: 0; color: #1a1a1a; font-size: 24px;">P-SHOP</h1>
                    </div>

                    <!-- Main Content -->
                    <div class="content-padding">
                        <h2 style="color: #333; font-size: 20px; margin-bottom: 15px;">تایید هویت</h2>
                        <p style="color: #666; font-size: 14px; line-height: 1.6;">
                            سلام <strong>{{ user_name }}</strong>,<br>
                            کد تایید ورود شما به سیستم است:
                        </p>

                        <div class="otp-box">
                            <span class="otp-code">{{ otp_code }}</span>
                        </div>

                        <p style="color: #999; font-size: 12px;">
                            این کد پس از چند دقیقه منقضی می‌شود.
                        </p>
                    </div>

                    <!-- Footer -->
                    <div class="footer">
                        <p style="margin: 0;">&copy; 2026 P-SHOP. تمامی حقوق محفوظ است.</p>
                    </div>

                </div>
            </td>
        </tr>
    </table>
</body>
</html>
{% endblock %}