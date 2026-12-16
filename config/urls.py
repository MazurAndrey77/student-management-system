from django.urls import path
from django.contrib.auth import views as auth
from students import views
urlpatterns = [path('',views.dashboard,name='dashboard'),path('register/',views.register,name='register'),path('login/',auth.LoginView.as_view(template_name='login.html'),name='login'),path('logout/',auth.LogoutView.as_view(),name='logout'),path('data/<str:kind>/',views.section,name='section'),path('data/<str:kind>/<int:pk>/',views.section,name='edit')]
