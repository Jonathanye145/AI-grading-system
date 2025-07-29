from django.urls import path
from . import views

urlpatterns = [
    path('submission/', views.SubmissionDetail.as_view(), name='submission-detail'),
]