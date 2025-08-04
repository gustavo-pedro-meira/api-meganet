from rest_framework import serializers
from ..models import Cliente, Endereco

class EnderecoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Endereco
        fields = ['id', 'rua', 'numero', 'bairro', 'cidade', 'estado']

class ClienteSerializer(serializers.ModelSerializer):
    endereco = serializers.PrimaryKeyRelatedField(queryset=Endereco.objects.all(), required=False, allow_null=True)
    
    class Meta:
        model = Cliente
        fields = ['id', 'nome', 'numero', 'endereco', 'observacao']