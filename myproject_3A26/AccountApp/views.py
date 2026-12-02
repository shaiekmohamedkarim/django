from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render
from django.views.generic import ListView

from .models import Doctor, Patient


def bonjour(request, classe):
    return HttpResponse(f"Bonjour {classe}")


class ListMedecin(ListView):
    model = Doctor
    template_name = "AccountApp/medecin_list.html"
    context_object_name = "doctors"

    def get_queryset(self):
        return Doctor.objects.prefetch_related("specialties").order_by("username")


def DetailMedecin(request, doctor_id):
    doctor = get_object_or_404(
        Doctor.objects.prefetch_related("specialties"),
        pk=doctor_id,
    )
    appointments = doctor.appointments.select_related("patient").order_by("appointment_date")
    return render(
        request,
        "AccountApp/medecin_detail.html",
        {"doctor": doctor, "appointments": appointments},
    )


class ListPatient(ListView):
    model = Patient
    template_name = "AccountApp/patient_list.html"
    context_object_name = "patients"
    queryset = Patient.objects.order_by("last_name", "first_name")
