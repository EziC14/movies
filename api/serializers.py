from rest_framework import serializers
from .models import *

class PeliculaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pelicula
        fields = ['id', 'titulo', 'duracionMin', 'estado', 'clasificacion', 'genero', 'fechaEstreno']
        read_only_fields = ['created_by', 'updated_by', 'deleted_at', 'deleted_by', 'is_active']

class TurnoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Turno
        fields = '__all__'
        read_only_fields = ['created_by', 'updated_by', 'deleted_at', 'deleted_by', 'is_active']
