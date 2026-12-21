resource "yandex_storage_bucket" "static" {
  access_key              = null
  bucket                  = var.static_bucket_name
  bucket_prefix           = null
  default_storage_class   = "STANDARD"
  disabled_statickey_auth = false
  folder_id               = var.folder_id
  force_destroy           = null
  max_size                = 1073741824
  secret_key              = null # sensitive
  tags                    = {}
  anonymous_access_flags {
    config_read = false
    list        = false
    read        = true
  }
  versioning {
    enabled = false
  }
}

# __generated__ by Terraform from "fhm5ut9lnq0pl6jif0rs"
