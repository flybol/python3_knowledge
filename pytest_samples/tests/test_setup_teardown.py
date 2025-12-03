def setup_module():
    print('测试模块准备')

def teardown_module():
    print('测试模块清理')

def setup_function():
    print('测试函数准备')

def teardown_function():
    print('测试函数清理')

def test_add(): # 测试函数需以test_开头
    def add(a, b):
        return a + b
    print('测试add')
    assert add(1, 2) == 3,"测试失败 1+2不等于3"


#测试类
class TestAdd:  # 测试类
    def setup_class(self):
        print('测试类准备')
    def teardown_class(self):
        print('测试类清理')

    def setup_method(self):
        print('测试方法准备')

    def teardown_method(self):
        print('测试方法清理')

    def test_add_01(self):  # 测试方法
        """测试加法01"""
        s = 1 + 2
        print('测试add_01')
        assert s == 3, f'断言失败, {s} != 3'  # 断言