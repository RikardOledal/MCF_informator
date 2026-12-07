variable "resource-group-name" {
  default = "rg-bprepared"
  type    = string
}

variable "location" {
  type    = string
  default = "switzerlandnorth" 
}

variable "project_name" {
  default = "bprepared"
}

variable "acr_name" {
  default = "acrdemo"
}

variable "image_tag" {
  default = "latest"
}

