from storages.backends.s3boto3 import S3Boto3Storage

class PublicS3Boto3Storage(S3Boto3Storage):
    def url(self, name):
        return f"https://{self.bucket_name}.s3.amazonaws.com/{name}"
