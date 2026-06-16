from django.contrib import admin


class DashboardAdmin(admin.AdminSite):
    site_header = "COFINANCE CI - Administration"
    site_title = "COFINANCE CI Admin"
    index_title = "Tableau de bord administrateur"


# Personnalisation du site admin par défaut
admin.site.site_header = "COFINANCE CI - Administration"
admin.site.site_title = "COFINANCE CI Admin"
admin.site.index_title = "Tableau de bord"