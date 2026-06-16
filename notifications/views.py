from rest_framework import generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Notification
from .serializers import NotificationSerializer


class NotificationListView(generics.ListAPIView):
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(destinataire=self.request.user)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def marquer_lu(request, pk):
    try:
        notif = Notification.objects.get(pk=pk, destinataire=request.user)
        notif.est_lu = True
        notif.save()
        return Response({'status': 'notification marquée comme lue'})
    except Notification.DoesNotExist:
        return Response({'error': 'Notification introuvable'}, status=404)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def marquer_tout_lu(request):
    Notification.objects.filter(
        destinataire=request.user,
        est_lu=False
    ).update(est_lu=True)
    return Response({'status': 'toutes les notifications marquées comme lues'})


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def non_lues(request):
    count = Notification.objects.filter(
        destinataire=request.user,
        est_lu=False
    ).count()
    return Response({'non_lues': count})


# ==================== VUE POUR LE TEMPLATE HTML ====================

@login_required
def notifications_list(request):
    """Liste des notifications pour le template HTML"""
    
    notifications = Notification.objects.filter(
        destinataire=request.user
    ).order_by('-created_at')
    
    context = {
        'notifications': notifications,
        'non_lues': notifications.filter(est_lu=False).count(),
    }
    
    return render(request, 'notifications.html', context)