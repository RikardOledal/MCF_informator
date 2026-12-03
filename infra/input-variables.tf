variable "resource-group-name" {
  default = "rg-bPrepared"
  type    = string
}

variable "location" {
  type    = string
  default = "norwayeast" 
}

variable "project_name" {
  default = "bPrepared"
}

variable "acr_name" {
  default = "acrdemo"
}

variable "image_tag" {
  default = "latest"
}

