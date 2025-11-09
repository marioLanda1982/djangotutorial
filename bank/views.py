

# Create your views here.
from django.http import HttpResponse


def indexBank(request):
    return HttpResponse("Hello, world. You're at the bank index.")