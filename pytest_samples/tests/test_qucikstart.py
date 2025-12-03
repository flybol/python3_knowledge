
def test_add(): # 测试函数需以test_开头
    def add(a, b):
        return a + b
    assert add(1, 2) == 3

class UserService:
    def register(self, username, password):
        if username == 'admin' and password == '123456':
            return True
        else:
            return False

#测试类
class TestUserService:
    def test_register(self):
        user_service = UserService()
        result = user_service.register('admin', '123456')
        assert result == True

