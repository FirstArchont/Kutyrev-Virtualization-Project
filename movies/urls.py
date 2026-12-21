from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('login/', views.login_view, name='login'),
    path('logout_view', views.logout_view, name='logout'),
    path('register/', views.register, name="register"),
    path('movie/<str:movieName>', views.moviePage, name="moviePage"),
    path('book_tickets/<str:movieName>', views.bookTicket, name="book_seat"),
    path('search/', views.search, name='search'),
    path('error/', views.error, name="error"),
    path('shows/<str:movie>/<str:city>/<str:day>/<str:hall>', views.shows, name="shows"),
    path('seats/<int:show>', views.seats, name="seats"),
    path('ticket', views.ticket, name="ticket"),
    path('hold', views.hold, name="hold"),
    path('tickets', views.allTickets, name="allTickets"),
    path('movies', views.allMovies, name="allMovies"),
    path('profile/', views.profile, name="profile"),
    path('tickets/<int:ticketId>/delete', views.delete_ticket, name="deleteTicket")
]