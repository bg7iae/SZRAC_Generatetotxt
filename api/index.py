from flask import Flask, render_template, request, send_from_directory, jsonify
import os
import re
import tempfile
import codecs

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

# 处理 /static 目录下的静态文件
@app.route('/static/<path:filename>')
def send_static(filename):
    return send_from_directory('static', filename)

@app.route('/download', methods=['POST'])
def download():
    # 获取表单数据
    data = request.form
    identity = data.get('identity').upper()  # Convert to uppercase
    name = data.get('name')

    # 验证身份证件号
    if not re.match("^[0-9A-Z]{1,18}$", identity):
        return jsonify({"error": "Invalid identity number."}), 400

    # 验证邮政编码
    postal_code = data.get('postal_code')
    if not re.match("^[0-9]{6}$", postal_code):
        return jsonify({"error": "Invalid postal code."}), 400

    # 验证联系电话
    phone = data.get('phone')
    if not re.match("^[0-9]{11}$", phone):
        return jsonify({"error": "Invalid phone number."}), 400

    # 验证 QQ
    qq = data.get('qq')
    if not re.match("^[0-9]{4,13}$", qq):
        return jsonify({"error": "Invalid QQ number."}), 400

    # 验证电子邮箱
    email = data.get('email')
    if not re.match(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$", email):
        return jsonify({"error": "Invalid email address."}), 400

    # 获取并合并出生日期
    birth_year = data.get('year')
    birth_month = data.get('month')
    birth_day = data.get('day')
    birthdate = f"{birth_year}.{birth_month.zfill(2)}.{birth_day.zfill(2)}"

    # 格式化数据为 txt 格式
    content = (
    f"身份证件号 = {identity}\r\n"
    f"姓名 = {name}\r\n"
    f"性别 = {data.get('gender')}\r\n"
    f"出生日期 = {birthdate}\r\n"
    f"原呼号 = \r\n"
    f"申请操作类别 = A\r\n"
    f"考试通过日期（由考试机构填写） = \r\n"
    f"考试通过地点（由考试机构填写） = \r\n"
    f"邮寄地址-省区市 = {data.get('province')}\r\n"
    f"邮寄地址-地市县 = {data.get('city')}\r\n"
    f"邮寄地址-街道门牌 = {data.get('address_detail')}\r\n"
    f"邮政编码 = {postal_code}\r\n"
    f"联系电话 = {phone}\r\n"
    f"电子邮箱 = {email}\r\n"
    f"QQ = {qq}\r\n"
    f"备注 = {data.get('remarks')}\r\n"
    )

    # 使用tempfile在临时目录中创建文件
    _, temp_filename = tempfile.mkstemp()
    with codecs.open(temp_filename, 'w', encoding="GB18030", errors="replace") as file:
        file.write(content)

    # 提供文件下载
    return send_from_directory(os.path.dirname(temp_filename), os.path.basename(temp_filename), as_attachment=True, download_name=f"报名表-{name}[{identity}].txt")

if __name__ == '__main__':
    app.run(debug=True)