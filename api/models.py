from django.db import models
from django.contrib.auth import get_user_model
from security.models import Updater
import uuid

class Pelicula(Updater):
	ESTADO_CHOICES = [
		('activo', 'Activo'),
		('inactivo', 'Inactivo'),
	]
	CLASIFICACION_CHOICES = [
		('G', 'G'),
		('PG', 'PG'),
		('PG-13', 'PG-13'),
		('R', 'R'),
		('NC-17', 'NC-17'),
	]
	id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
	titulo = models.CharField(max_length=255, unique=True)
	sinopsis = models.TextField()
	duracionMin = models.PositiveIntegerField()
	clasificacion = models.CharField(max_length=10, choices=CLASIFICACION_CHOICES)
	genero = models.JSONField(default=list)
	estado = models.CharField(max_length=10, choices=ESTADO_CHOICES, default='activo')
	fechaEstreno = models.DateField()

	def __str__(self):
		return self.titulo
	
	class Meta:
		db_table = 'peliculas'
		verbose_name = 'Pelicula'
		verbose_name_plural = 'Peliculas' 

class Turno(Updater):
	FORMATO_CHOICES = [
		('2D', '2D'),
		('3D', '3D'),
	]
	ESTADO_CHOICES = [
		('activo', 'Activo'),
		('inactivo', 'Inactivo'),
	]
	id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
	pelicula = models.ForeignKey(Pelicula, on_delete=models.CASCADE, related_name='turnos')
	sala = models.CharField(max_length=50)
	inicio = models.DateTimeField()
	fin = models.DateTimeField()
	precio = models.DecimalField(max_digits=8, decimal_places=2)
	idioma = models.CharField(max_length=10)
	formato = models.CharField(max_length=2, choices=FORMATO_CHOICES)
	aforo = models.PositiveIntegerField()
	estado = models.CharField(max_length=10, choices=ESTADO_CHOICES, default='activo')

	def __str__(self):
		return f"{self.pelicula.titulo} - {self.sala} ({self.inicio} - {self.fin})"

	class Meta:
		unique_together = ('sala', 'inicio', 'fin')
		indexes = [
			models.Index(fields=['sala', 'inicio', 'fin']),
			models.Index(fields=['pelicula']),
		]
		db_table = 'turnos'
		verbose_name = 'Turno'
		verbose_name_plural = 'Turnos'
