
import pathlib, boto3
from .settings import SETTINGS
class S3Store:
    def __init__(self):
        sess = boto3.session.Session(region_name=SETTINGS.s3_region)
        self.s3 = sess.client("s3", endpoint_url=SETTINGS.s3_endpoint) if SETTINGS.s3_endpoint else sess.client("s3")
        self.bucket = SETTINGS.s3_bucket
        self.prefix = SETTINGS.s3_prefix.rstrip("/")
    def upload_dir(self, local_dir: str, job_id: str):
        p = pathlib.Path(local_dir)
        for f in p.iterdir():
            if f.is_file():
                key = f"{self.prefix}/{job_id}/{f.name}"
                self.s3.upload_file(str(f), self.bucket, key)
        return f"s3://{self.bucket}/{self.prefix}/{job_id}/"
