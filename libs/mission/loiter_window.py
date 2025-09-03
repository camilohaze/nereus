
def decide_loiter(ss_predictor, current_ss:int, ss_max:int=5)->bool:
    """Devuelve True si conviene esperar (loiter) por ventana mejor."""
    if current_ss >= ss_max: 
        return True
    return ss_predictor.should_loiter()
