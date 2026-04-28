import random
import string

# 生成6位短码
def generate_short_code():
    characters = string.ascii_letters + string.digits
    short_code = ''.join(random.choice(characters) for _ in range(6))
    return short_code

# 统一响应格式
def create_response(code=0, msg="success", data=None):
    return {
        "code": code,
        "msg": msg,
        "data": data
    }
