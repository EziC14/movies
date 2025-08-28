from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import Pelicula, Turno
from .serializers import PeliculaSerializer, TurnoSerializer
from rest_framework.exceptions import ValidationError
from django.db.models import Q

class CustomResponseViewSet(viewsets.ModelViewSet):
	def list(self, request, *args, **kwargs):
		response = super().list(request, *args, **kwargs)
		# Si la respuesta es paginada, incluye el total
		data = response.data
		total = None
		if isinstance(data, dict) and 'results' in data:
			results = data['results']
			total = data.get('count', len(results))
			data = results
		else:
			total = len(data) if isinstance(data, list) else 1
		resp = self._format_response(data, details='Consulta exitosa')
		if total is not None:
			resp.data['total'] = total
		return resp

	def retrieve(self, request, *args, **kwargs):
		response = super().retrieve(request, *args, **kwargs)
		return self._format_response(response.data, details='Detalle obtenido correctamente')

	def create(self, request, *args, **kwargs):
		response = super().create(request, *args, **kwargs)
		return self._format_response(response.data, status='CREATED', details='Creado correctamente')

	def update(self, request, *args, **kwargs):
		response = super().update(request, *args, **kwargs)
		return self._format_response(response.data, status='UPDATED', details='Actualizado correctamente')

	def destroy(self, request, *args, **kwargs):
		response = super().destroy(request, *args, **kwargs)
		return self._format_response({}, status='DELETED', details='Eliminado correctamente')

	def _format_response(self, data, status='OK', message='', code=200, details=None):
		from rest_framework.response import Response
		if status not in ['OK', 'ERROR']:
			status = 'OK'
		resp = {
			'status': status,
			'code': code,
			'data': data
		}
		if details is not None:
			resp['details'] = details
		return Response(resp, status=code)

	def handle_exception(self, exc):
		from rest_framework.views import exception_handler
		response = exception_handler(exc, self.get_exception_handler_context())
		code = 400
		details = "Error desconocido"
		if response is not None:
			code = response.status_code
			# Si el error tiene 'detail', úsalo como string
			if hasattr(exc, 'detail'):
				if isinstance(exc.detail, dict):
					# Toma el primer valor del dict como string
					details = next(iter(exc.detail.values()), "Error de validación")
				else:
					details = str(exc.detail)
			else:
				details = str(exc)
		else:
			details = str(exc)
		return self._format_response({}, status='ERROR', code=code, details=details)

class PeliculaViewSet(CustomResponseViewSet):	
	queryset = Pelicula.objects.filter(deleted_at=None)
	serializer_class = PeliculaSerializer
	filter_backends = [DjangoFilterBackend, filters.SearchFilter]
	filterset_fields = ['estado']
	search_fields = ['titulo']

	def get_queryset(self):
		queryset = super().get_queryset()
		genero = self.request.query_params.get('genero')
		if genero:
			queryset = queryset.filter(genero__contains=[genero])
		return queryset
	
	@action(detail=False, methods=['get'], url_path='generos')
	def generos(self, request):
		generos = Pelicula.objects.values_list('genero', flat=True)
		all_genres = set()
		for g_list in generos:
			if isinstance(g_list, list):
				all_genres.update(g_list)
		return Response({
			'status': 'OK',
			'code': 200,
			'data': list(all_genres),
			'details': 'Lista de géneros'
		})

class TurnoViewSet(CustomResponseViewSet):
	queryset = Turno.objects.filter(deleted_at=None)
	serializer_class = TurnoSerializer
	filter_backends = [DjangoFilterBackend, filters.SearchFilter]
	filterset_fields = ['pelicula', 'sala', 'inicio', 'fin', 'estado']
	search_fields = []

	def get_queryset(self):
		queryset = super().get_queryset()
		desde = self.request.query_params.get('desde')
		hasta = self.request.query_params.get('hasta')
		if desde:
			queryset = queryset.filter(inicio__gte=desde)
		if hasta:
			queryset = queryset.filter(fin__lte=hasta)
		return queryset


	def validate_no_overlap(self, turno):
		# Validar solapamiento de turnos en la misma sala
		overlapping_turns = Turno.objects.filter(
			sala=turno.sala,
			inicio__lt=turno.fin,
			fin__gt=turno.inicio,
			deleted_at=None
		)
		if turno.pk:
			overlapping_turns = overlapping_turns.exclude(pk=turno.pk)
		if overlapping_turns.exists():
			raise ValidationError({'detail': 'Solape de turno en la misma sala.'})

	def validate_duracion(self, turno):
		# Validar que la duración de la película cabe entre inicio y fin
		minutos = (turno.fin - turno.inicio).total_seconds() / 60
		if minutos < turno.pelicula.duracionMin:
			raise ValidationError({'detail': 'La duración de la película no cabe en el turno.'})
		if turno.fin <= turno.inicio:
			raise ValidationError({'detail': 'La hora de fin debe ser mayor que la de inicio.'})

	def perform_create(self, serializer):
		turno = serializer.save()
		self.validate_no_overlap(turno)
		self.validate_duracion(turno)

	def perform_update(self, serializer):
		turno = serializer.save()
		self.validate_no_overlap(turno)
		self.validate_duracion(turno)
