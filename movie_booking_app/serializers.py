from rest_framework import serializers
from .models import Movie, Show, Booking
from django.contrib.auth.models import User


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)


class SeatBookingSerializer(serializers.Serializer):
    seat_number = serializers.CharField(max_length=10)


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password')

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        return user


class MovieSerializer(serializers.ModelSerializer):
    url = serializers.HyperlinkedIdentityField(view_name='movie-detail', read_only=True)
    shows_url = serializers.HyperlinkedIdentityField(view_name='movie-shows', lookup_field='pk')

    class Meta:
        model = Movie
        fields = ('url', 'shows_url', 'id', 'title', 'duration_minutes')


class ShowSerializer(serializers.ModelSerializer):
    movie_title = serializers.ReadOnlyField(source='movie.title')
    book_url = serializers.HyperlinkedIdentityField(view_name='book-show', lookup_field='pk')

    class Meta:
        model = Show
        fields = ('id', 'movie', 'movie_title', 'screen_name', 'date_time', 'total_seats', 'book_url')


class BookingSerializer(serializers.ModelSerializer):
    user_username = serializers.ReadOnlyField(source='user.username')
    movie_title = serializers.ReadOnlyField(source='show.movie.title')
    show_date_time = serializers.ReadOnlyField(source='show.date_time')
    cancel_url = serializers.HyperlinkedIdentityField(view_name='cancel-booking', lookup_field='pk')

    class Meta:
        model = Booking
        fields = ('id', 'user', 'user_username', 'show', 'movie_title', 'show_date_time', 'seat_number', 'status', 'created_at', 'cancel_url')
        read_only_fields = ('user', 'status', 'created_at')
