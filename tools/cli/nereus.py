
import click, json, requests
@click.group()
def cli(): pass
@cli.command()
@click.option('--host', default='http://127.0.0.1:8000')
def train(host):
    r=requests.post(f"{host}/ml/train"); print(json.dumps(r.json(), indent=2))
@cli.command()
@click.option('--host', default='http://127.0.0.1:8000')
def ocean(host):
    r=requests.post(f"{host}/ocean/load"); print(json.dumps(r.json(), indent=2))
if __name__=='__main__': cli()
