#creating an S3 bucket
resource "aws_s3_bucket" "my_bucket" {
  bucket = var.bucket_name

}


#setting the ownership of the public to the owner itself

resource "aws_s3_bucket_ownership_controls" "bucket_ownership" {
  bucket = aws_s3_bucket.my_bucket.id

  rule {
    object_ownership = "BucketOwnerPreferred"
  }
}

#setting up an acl
resource "aws_s3_bucket_acl" "acl_public" {
  depends_on = [aws_s3_bucket_ownership_controls.bucket_ownership,
  aws_s3_bucket_public_access_block.public_access]

  bucket = aws_s3_bucket.my_bucket.id
  acl    = "public-read" #to allow all.
}

# making the bucket open to the public access
resource "aws_s3_bucket_public_access_block" "public_access" {
  bucket = aws_s3_bucket.my_bucket.id

  block_public_acls       = false
  block_public_policy     = false
  ignore_public_acls      = false
  restrict_public_buckets = false
}


#uploading the files to the bucket
resource "aws_s3_object" "index" {
  bucket       = aws_s3_bucket.my_bucket.id
  key          = "index.html"      #name of the file 
  source       = "site/index.html" #location of the file
  acl          = "public-read"
  content_type = "text/html" #format of the file
}

resource "aws_s3_object" "error" {
  bucket       = aws_s3_bucket.my_bucket.id
  key          = "error.html"      #name of the file 
  source       = "site/error.html" #location of the file
  acl          = "public-read"
  content_type = "text/html" #format of the file
}


# enabling website configuration
resource "aws_s3_bucket_website_configuration" "example" {
  bucket = aws_s3_bucket.my_bucket.id

  index_document {
    suffix = "index.html"
  }

  error_document {
    key = "error.html"
  }
  depends_on = [ aws_s3_bucket_acl.acl_public ]
}
