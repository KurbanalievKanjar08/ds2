from rest_framework import permissions

class IsOwnerOrAdmin(permissions.BasePermission):
    """
    Пользователь может изменять/удалять только свои объекты.
    Администратор может изменять/удалять любые объекты.
    """
    
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True

        if hasattr(obj, 'owner'):
            return obj.owner == request.user or request.user.role == 'admin'
        elif hasattr(obj, 'user'):
            return obj.user == request.user or request.user.role == 'admin'
        
        return False

class IsAdminOrReadOnly(permissions.BasePermission):
    """
    Разрешает создание/изменение только администраторам.
    Остальные могут только читать.
    """
    
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.role == 'admin'