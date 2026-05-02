output "cluster_name" {
  value = aws_eks_cluster.main.name
}

output "cluster_endpoint" {
  value = aws_eks_cluster.main.endpoint
}

output "ecr_repository_url" {
  value = aws_ecr_repository.api.repository_url
}

output "s3_bucket_name" {
  value = aws_s3_bucket.data.bucket
}

output "kinesis_stream_name" {
  value = aws_kinesis_stream.events.name
}
