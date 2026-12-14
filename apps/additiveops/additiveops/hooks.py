app_name = "additiveops"
app_title = "Additive Ops"
app_publisher = "Fafadia Tech"
app_description = "3D print farm operations layer on ERPNext"
app_email = "sidharth@fafadiatech.com"
app_license = "mit"
app_logo_url = "/assets/additiveops/images/additiveops-logo.png"
required_apps = ["erpnext"]

# Each item in the list is shown as a tile on the Apps screen (/apps, /desk).
# app_logo_url alone only covers in-app surfaces (e.g. the app switcher once inside
# a module) - the Apps screen tile needs this hook explicitly.
add_to_apps_screen = [
	{
		"name": "additiveops",
		"logo": app_logo_url,
		"title": app_title,
		"route": "/app/production-job",
	}
]

after_install = "additiveops.setup.install.after_install"
after_migrate = "additiveops.setup.install.after_migrate"
