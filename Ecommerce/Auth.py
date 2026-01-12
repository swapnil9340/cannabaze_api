from decouple import config

Database={
"default": {
"ENGINE": "django.db.backends.postgresql_psycopg2",
"NAME": "postgres",
"USER" : "postgres",
"PASSWORD" : "Selnox123",
"HOST" : "database-3.cpimvtecdzns.us-east-1.rds.amazonaws.com",
"PORT" : "5432",
}
}

AWS_ACCESS_KEY_ID =  config('AWS_ACCESS_KEY_ID')
AWS_SECRET_ACCESS_KEY = config('AWS_SECRET_ACCESS_KEY')
AWS_STORAGE_BUCKET = "selnoxmedia"
AWS_S3_SIGNATURE = 's3v4'
AWS_S3_FILE = False 
AWS_DEFAULT = None
AWS_S3 = True
DEFAULT_FILE = 'storages.backends.s3boto3.S3Boto3Storage'
AWS_S3_OBJECT_PARAMETERS = {
    'CacheControl': 'max-age=315360000, immutable',  # Cache for 10 years and mark as immutable
}


EMAIL_BACKEND_ = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST_ = "smtp.gmail.com"
EMAIL_HOST_USER_ = 'selnoxinfo@gmail.com'
EMAIL_HOST_PASSWORD_ = 'ddylfolnferwhjue'
EMAIL_PORT_ = 587
EMAIL_USE_TLS_ = True
DEFAULT_FROM_EMAIL_ = EMAIL_HOST_USER_


sendemailfrom='weedxselnox@gmail.com'
passwordfrom='cbseekrjymhpiydc'
