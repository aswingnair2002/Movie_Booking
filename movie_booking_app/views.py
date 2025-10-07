from django.shortcuts import render
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .serializers import UserSerializer, MovieSerializer, ShowSerializer, BookingSerializer, LoginSerializer, SeatBookingSerializer
from .models import Movie, Show, Booking
from django.contrib.auth.models import User
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample
from rest_framework_simplejwt.views import TokenObtainPairView


# Create your views here.


@extend_schema(
    tags=['User Management'],
    operation_id='signup',
    request=UserSerializer, # For signup request body
    responses={201: UserSerializer} # For successful signup response
)
class SignupView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = (permissions.AllowAny,)


@extend_schema(
    tags=['User Management'],
    operation_id='login',
    request=LoginSerializer, # For login request body
    responses={200: {'type': 'object', 'properties': {'refresh': {'type': 'string'}, 'access': {'type': 'string'}}}} # For successful login response
)
class CustomTokenObtainPairView(TokenObtainPairView):
    # This class is just to add schema for drf-spectacular
    pass


@extend_schema(
    tags=['Movies'],
    operation_id='list_movies',
    responses={200: MovieSerializer(many=True)}
)
class MovieListView(generics.ListAPIView):
    queryset = Movie.objects.all()
    serializer_class = MovieSerializer
    permission_classes = (permissions.IsAuthenticated,)


@extend_schema(
    tags=['Movies'],
    operation_id='retrieve_movie_detail',
    responses={200: MovieSerializer}
)
class MovieDetailView(generics.RetrieveAPIView):
    queryset = Movie.objects.all()
    serializer_class = MovieSerializer
    permission_classes = (permissions.IsAuthenticated,)


@extend_schema(
    tags=['Shows'],
    operation_id='list_movie_shows',
    parameters=[
        OpenApiParameter(name='pk', type=int, location=OpenApiParameter.PATH, description='ID of the movie')
    ],
    responses={200: ShowSerializer(many=True)}
)
class MovieShowListView(generics.ListAPIView):
    serializer_class = ShowSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        movie_id = self.kwargs['pk']
        return Show.objects.filter(movie__id=movie_id).order_by('date_time')


@extend_schema(
    tags=['Bookings'],
    operation_id='book_seat',
    request=SeatBookingSerializer, # For booking request body
    parameters=[
        OpenApiParameter(name='pk', type=int, location=OpenApiParameter.PATH, description='ID of the show')
    ],
    responses={201: BookingSerializer} # For successful booking response
)
class BookShowView(APIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = BookingSerializer

    def post(self, request, pk):
        show = generics.get_object_or_404(Show, pk=pk)
        seat_number = request.data.get('seat_number')

        if not seat_number or not isinstance(seat_number, str) or len(seat_number) > 10:
            return Response({'error': 'A valid seat number (e.g., A1, B2) is required and must be a string up to 10 characters.'}, status=status.HTTP_400_BAD_REQUEST)

        if Booking.objects.filter(show=show, seat_number=seat_number, status='booked').exists():
            return Response({'error': 'This seat is already booked.'}, status=status.HTTP_400_BAD_REQUEST)

    
        booked_seats_count = Booking.objects.filter(show=show, status='booked').count()
        if booked_seats_count >= show.total_seats:
            return Response({'error': 'All seats for this show are booked.'}, status=status.HTTP_400_BAD_REQUEST)

        booking = Booking.objects.create(
            user=request.user,
            show=show,
            seat_number=seat_number,
            status='booked'
        )
        serializer = BookingSerializer(booking, context={'request': request})
        return Response(serializer.data, status=status.HTTP_201_CREATED)


@extend_schema(
    tags=['Bookings'],
    operation_id='cancel_booking',
    request=None, # No request body for cancellation
    parameters=[
        OpenApiParameter(name='pk', type=int, location=OpenApiParameter.PATH, description='ID of the booking')
    ],
    responses={200: BookingSerializer} # For successful cancellation response
)
class CancelBookingView(APIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = BookingSerializer

    def post(self, request, pk):
        booking = generics.get_object_or_404(Booking, pk=pk, user=request.user)

        if booking.status == 'cancelled':
            return Response({'message': 'Booking is already cancelled.'}, status=status.HTTP_200_OK)

        booking.status = 'cancelled'
        booking.save()
        serializer = BookingSerializer(booking, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK)


@extend_schema(
    tags=['Bookings'],
    operation_id='list_my_bookings',
    responses={200: BookingSerializer(many=True)}
)
class MyBookingsView(generics.ListAPIView):
    serializer_class = BookingSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user).order_by('-created_at')


@extend_schema(
    tags=['General'],
    operation_id='home_page',
    responses={200: {'type': 'object', 'properties': {'message': {'type': 'string'}}}})
def home(request):
    return Response({'message': 'Welcome to the Movie Booking API!'})
