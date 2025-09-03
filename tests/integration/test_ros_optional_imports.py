def test_ros_handler_optional_import():
    # El módulo debe importar aunque ROS 2 no esté instalado (proporciona no-op)
    import importlib
    mod = importlib.import_module('services.ia.ros_handler')
    assert hasattr(mod, 'run_ros_node')
