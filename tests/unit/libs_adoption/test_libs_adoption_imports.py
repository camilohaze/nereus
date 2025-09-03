def test_libs_adoption_imports():
    import libs.sensors.calibration  # was libs.calib
    import libs.maps.geo             # was libs.geo
    import libs.logging.obs          # was libs.obs
    import libs.sensors.hal          # from libs.hw (default)
    import libs.comms.hal            # from libs.hw (comms)
