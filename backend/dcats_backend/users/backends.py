# type: ignore

from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend

User = get_user_model()

class EmailBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        # 'username' argument will contain the email 
        # if the user enters it in the username field
        try:
            # Use filter().first() instead of get() to handle cases where 
            # multiple users might have been created with the same email
            user = User.objects.filter(email=username).first()
        except Exception:
            return None
        
        if user and user.check_password(password or "") and self.user_can_authenticate(user):
            return user
        return None



