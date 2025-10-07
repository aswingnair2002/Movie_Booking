from django.urls import path
from .views import SignupView, CustomTokenObtainPairView, MovieListView, MovieDetailView, MovieShowListView, BookShowView, CancelBookingView, MyBookingsView, home

urlpatterns = [
    path('signup/', SignupView.as_view(), name='signup'),
    path('login/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('movies/', MovieListView.as_view(), name='movie-list'),
    path('movies/<int:pk>/shows/', MovieShowListView.as_view(), name='movie-shows'),
    path('shows/<int:pk>/book/', BookShowView.as_view(), name='book-show'),
    path('my-bookings/', MyBookingsView.as_view(), name='my-bookings'),
    path('bookings/<int:pk>/cancel/', CancelBookingView.as_view(), name='cancel-booking'),

    # Other necessary endpoints
    path('', home, name='home'),
    path('movies/<int:pk>/', MovieDetailView.as_view(), name='movie-detail'),
]
