from rest_framework import viewsets
from ..models import Cliente, Endereco
from .serializers import ClienteSerializer, EnderecoSerializer
from rest_framework.permissions import AllowAny
from rest_framework.filters import OrderingFilter
from django.contrib.postgres.search import TrigramSimilarity


class ClienteViewSet(viewsets.ModelViewSet):
    queryset = Cliente.objects.all()
    serializer_class = ClienteSerializer
    permission_classes = [AllowAny]
    filter_backends = [OrderingFilter]
    ordering_fields = ["nome", "numero"]
    ordering = ["nome"]

    def get_queryset(self):
        queryset = ClienteViewSet.queryset
        query = self.request.query_params.get('search', None)
        if query:
            queryset = queryset.annotate(
                similarity=TrigramSimilarity('nome', query) 
            ).filter(similarity__gt=0.1).order_by('-similarity')
        return queryset

class EnderecoViewSet(viewsets.ModelViewSet):
    queryset = Endereco.objects.all()
    serializer_class = EnderecoSerializer
    permission_classes = [AllowAny]
    filter_backends = [OrderingFilter]
    ordering_fields = ["estado", "cidade", "rua", "bairro"]
    ordering = ["estado"]
