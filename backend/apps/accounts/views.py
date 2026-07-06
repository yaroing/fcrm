from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import UserSerializer


class MeView(APIView):
    """Renvoie le profil de l'utilisateur connecté (rôle, organisation…)."""

    permission_classes = [IsAuthenticated]

    @extend_schema(summary="Profil de l'utilisateur connecté", responses=UserSerializer)
    def get(self, request):
        return Response(UserSerializer(request.user).data)


class LogoutView(APIView):
    """
    Déconnexion : blackliste le refresh token fourni.
    (Le blacklisting effectif nécessite l'app token_blacklist ; à défaut,
    la déconnexion côté client supprime simplement les tokens.)
    """

    permission_classes = [IsAuthenticated]

    @extend_schema(summary="Déconnexion (invalide le refresh token)")
    def post(self, request):
        refresh = request.data.get("refresh")
        if refresh:
            try:
                RefreshToken(refresh).blacklist()
            except Exception:
                # token_blacklist non installé ou token déjà invalide : no-op.
                pass
        return Response(status=status.HTTP_205_RESET_CONTENT)
