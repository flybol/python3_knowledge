def pytest_addoption(parser):
    parser.addoption(
        "--run-slow", action="store_true", default=False,
        help="运行耗时较长的测试"
    )