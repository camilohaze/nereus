from .adaptive_selector import load_model_for_env

def run_inference(task: str, input_data: dict | list):
    params = input_data if isinstance(input_data, dict) else {}
    model, env = load_model_for_env(params, task=task)
    # normalizar a vector
    if isinstance(input_data, dict):
        keys = sorted(input_data.keys())
        vec = [input_data[k] for k in keys]
    else:
        vec = list(input_data)
    pred = model.predict([vec])[0]
    return {"task": task, "env": env, "prediction": pred}
