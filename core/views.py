from django.shortcuts import render

# Create your views here.

from django.http import HttpResponse
from .models import Arranque

def inicio(request):
    Arranque.objects.create()
    return HttpResponse(f"<h1>Kiosco</h1><p>Aperturas: {Arranque.objects.count()}</p>")