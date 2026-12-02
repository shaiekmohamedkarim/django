from django.contrib import messages
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from AccountApp.models import Patient
from .forms import AppointmentForm, UpdateRdvForm
from .models import Appointment


STATUS_SLUGS = {
    "en-attente": Appointment.Status.PENDING,
    "confirme": Appointment.Status.CONFIRMED,
    "annule": Appointment.Status.CANCELLED,
}


def rendez_vous_par_statut(request, status):
    status_value = STATUS_SLUGS.get(status)
    if status_value is None:
        raise Http404
    appointments = Appointment.objects.filter(status=status_value).select_related(
        "doctor", "patient"
    )
    return render(
        request,
        "AppointmentApp/rendez_vous_status.html",
        {"appointments": appointments, "status_label": appointments.model.Status(status_value).label},
    )


def DetailRdv(request, patient_id, rdv_id):
    patient = get_object_or_404(Patient, pk=patient_id)
    appointment = get_object_or_404(Appointment, pk=rdv_id, patient=patient)
    return render(
        request,
        "AppointmentApp/detail_rdv.html",
        {"patient": patient, "rdv": appointment},
    )


class MesRdv(ListView):
    model = Appointment
    template_name = "AppointmentApp/mes_rdv.html"
    context_object_name = "rdvs"

    def get_queryset(self):
        self.patient = get_object_or_404(Patient, pk=self.kwargs["patient_id"])
        return Appointment.objects.filter(patient=self.patient).select_related(
            "doctor", "patient"
        ).order_by("appointment_date")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["patient"] = self.patient
        return context


class UpdateRdv(UpdateView):
    model = Appointment
    form_class = UpdateRdvForm
    template_name = "AppointmentApp/update_rdv.html"
    context_object_name = "rdv"
    pk_url_kwarg = "rdv_id"

    def get_queryset(self):
        self.patient = get_object_or_404(Patient, pk=self.kwargs["patient_id"])
        return Appointment.objects.filter(
            patient=self.patient,
            status=Appointment.Status.PENDING,
        )

    def get_success_url(self):
        return reverse("mes_rdv", kwargs={"patient_id": self.kwargs["patient_id"]})


@require_POST
def AnnulerRdv(request, patient_id, rdv_id):
    patient = get_object_or_404(Patient, pk=patient_id)
    appointment = get_object_or_404(Appointment, pk=rdv_id, patient=patient)
    if appointment.status == Appointment.Status.PENDING:
        appointment.status = Appointment.Status.CANCELLED
        appointment.save(update_fields=("status", "updated_at"))
        messages.success(request, "Le rendez-vous a été annulé.")
    return redirect("mes_rdv", patient_id=patient.pk)


class DeleteRdv(DeleteView):
    model = Appointment
    template_name = "AppointmentApp/delete_rdv_confirm.html"
    context_object_name = "rdv"
    pk_url_kwarg = "rdv_id"

    def get_queryset(self):
        self.patient = get_object_or_404(Patient, pk=self.kwargs["patient_id"])
        return Appointment.objects.filter(patient=self.patient)

    def get_success_url(self):
        return reverse("liste_patients")


class RendezVousList(ListView):
    model = Appointment
    template_name = "AppointmentApp/appointment_list.html"
    context_object_name = "appointments"
    queryset = Appointment.objects.select_related("doctor", "patient").order_by(
        "-appointment_date"
    )


class RendezVousDetail(DetailView):
    model = Appointment
    template_name = "AppointmentApp/appointment_detail.html"
    context_object_name = "appointment"


class PrendreRdv(CreateView):
    model = Appointment
    form_class = AppointmentForm
    template_name = "AppointmentApp/prendre_rdv.html"

    def dispatch(self, request, *args, **kwargs):
        self.patient = get_object_or_404(Patient, pk=kwargs["patient_id"])
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.patient = self.patient
        form.instance.status = Appointment.Status.PENDING
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy("mes_rdv", kwargs={"patient_id": self.patient.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["patient"] = self.patient
        return context
