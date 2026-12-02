from django.urls import path, re_path

from . import views


urlpatterns = [
    re_path(
        r"^rendez-vous/(?P<status>en-attente|confirme|annule)/$",
        views.rendez_vous_par_statut,
        name="rendez_vous_par_statut",
    ),
    path("", views.RendezVousList.as_view(), name="liste_rendez_vous"),
    path("detail/<int:pk>/", views.RendezVousDetail.as_view(), name="detail_rendez_vous"),
    path("<int:patient_id>/mes-rdv/", views.MesRdv.as_view(), name="mes_rdv"),
    path("<int:patient_id>/nouveau/", views.PrendreRdv.as_view(), name="prendre_rdv"),
    path("<int:patient_id>/<int:rdv_id>/", views.DetailRdv, name="detail_rdv"),
    path("<int:patient_id>/<int:rdv_id>/modifier/", views.UpdateRdv.as_view(), name="modifier_rdv"),
    path("<int:patient_id>/<int:rdv_id>/annuler/", views.AnnulerRdv, name="annuler_rdv"),
    path("<int:patient_id>/<int:rdv_id>/supprimer/", views.DeleteRdv.as_view(), name="supprimer_rdv"),
]
