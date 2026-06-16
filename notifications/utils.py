from django.urls import path
from .views import (
    NotificationListView, 
    marquer_lu, 
    marquer_tout_lu, 
    non_lues,
    notifications_list  # ← AJOUTER CETTE IMPORT
)

urlpatterns = [
    path('', NotificationListView.as_view(), name='notification_list'),
    path('<int:pk>/read/', marquer_lu, name='marquer_lu'),
    path('mark-all-read/', marquer_tout_lu, name='marquer_tout_lu'),
    path('unread/', non_lues, name='non_lues'),
    path('list/', notifications_list, name='notifications_list'),  # ← AJOUTER CETTE LIGNE
]