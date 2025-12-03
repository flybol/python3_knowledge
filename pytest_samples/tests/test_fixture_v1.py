import pytest

@pytest.fixture()
def user():
    return 'admin', '123456'

@pytest.fixture
def login(user):  # Fixture函数可以引用(依赖)其他Fixture函数
    # 使用的user参数实际为调用user()函数后的返回值
    username, password = user
    print(f'{username} 登录')
    token = 'abcdef'
    yield token  # yield上为测试准备，yield下为测试清理
    print('退出登录')

def test_user_login(login):  # 引用(依赖)login方法
 # 使用login参数实际是调用login()函数的返回值即'abcdef'
    print('token =', login)

# 也可以标记使用指定Fixture函数，执行其测试准备即清理方法
@pytest.mark.userfixtures('login')
def test_add_project02():
    pass # 这种情况下拿不到Fixture函数的返回结果

