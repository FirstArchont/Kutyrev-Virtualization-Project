from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.db.models import Q
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.shortcuts import render, redirect
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from django.core.exceptions import ObjectDoesNotExist, ValidationError
from django.contrib.auth.validators import UnicodeUsernameValidator
from .models import User, City, Movie, Show, Ticket
from datetime import datetime, timedelta
from django.utils.timezone import now, localtime
import urllib.parse
import json

username_validator = UnicodeUsernameValidator()

_seat_holds = {}


def save_hold(user_id, show_id, seat_list):
    _seat_holds[(user_id, show_id)] = list(seat_list)


def get_hold(user_id, show_id):
    return _seat_holds.get((user_id, show_id))


def pop_hold(user_id, show_id):
    return _seat_holds.pop((user_id, show_id), None)


def login_view(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            messages.error(request, "Invalid username and/or password.")
            return redirect(reverse(login_view))
    else:
        if request.user.is_authenticated:
            return HttpResponseRedirect(reverse("index"))

        else:
            return render(request, "movies/login.html")

@login_required
def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("login"))

def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]
        city = request.POST["city"]
        try:
            city_obj = City.objects.get(name=city)
        except City.DoesNotExist:
            messages.error(request, "Invalid city selected.")
            return redirect(reverse(register))

        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            messages.error(request, "Passwords must match.")
            return redirect(reverse(register))

        try:
            user = User.objects.create_user(username, email, password, city=city_obj)
            user.save()
        except IntegrityError:
            messages.error(request, "Username already taken.")
            return redirect(reverse(register))
        login(request, user)
        return HttpResponseRedirect(reverse("index"))

    else:
        return render(request, "movies/register.html", {"cities":City.objects.all()})

def index(request):
    query = request.GET.get('q', '').strip()
    movies = Movie.objects.all()

    if query:
        movies = movies.filter(name__icontains=query)
        if not movies.exists():
            messages.error(request, 'Error: No such movie currently exists.')
            return redirect(reverse(error))

    return render(request, "movies/index.html", {"movies": movies})

def search(request):
    if request.method == 'POST':
        query = request.POST['q']

        movie = Movie.objects.filter(name__iexact=query).first()
        if movie:
            return redirect(reverse(moviePage, kwargs={'movieName': movie.name}))

        return redirect(reverse('index') + '?q=' + urllib.parse.quote(query))

    return redirect(reverse('index'))


def moviePage(request, movieName):
    return render(request, "movies/moviePage.html", {"movie": Movie.objects.get(name=movieName)})

@login_required
def bookTicket(request, movieName):

    current_city = request.user.city.name
    
    today = datetime.today()
    currentDate = today.strftime('%d %B, %Y')

    current_time = localtime().time()

    dayList = []

    for i in range(6):
        new_date = today + timedelta(days=i+1)
        dayList.append(new_date.strftime('%d %B, %Y'))

    current_movie = Movie.objects.get(name=movieName)
    shows = Show.objects.filter(movie=current_movie, city=request.user.city).filter(
        Q(date__gt=today) | Q(date=today, time__gte=current_time)
    ).order_by('date', 'time')

    context={
        "current_city": current_city,
        "movie": Movie.objects.get(name=movieName),
        "cities": City.objects.exclude(name=request.user.city.name),
        "today": currentDate,
        "dayList": dayList,
        "shows": shows
    }

    return render(request, "movies/book_seat.html", context)

def error(request):
    return render(request, "movies/error.html")
    
def shows(request, movie, city, day, hall):

    movie_obj = Movie.objects.get(name=movie)
    today = datetime.now().date()
    current_time = localtime().time()

    if city == "any":
        shows = Show.objects.filter(movie=movie_obj)
    else:
        cityName = City.objects.get(name=city)
        shows = Show.objects.filter(movie=movie_obj, city=cityName)

    if day != "any":
        datetime_obj = datetime.strptime(day, "%d %B, %Y")
        shows = shows.filter(date=datetime_obj.date())

    if hall != "any":
        shows = shows.filter(hall_type=hall)

    shows = shows.filter(Q(date__gt=today) | Q(date=today, time__gte=current_time))

    return JsonResponse([show.serialize() for show in shows.order_by('date', 'time')], safe=False)

def seats(request, show):

    current_show = Show.objects.get(pk=show)

    seats_data = json.loads(current_show.seats)

    return JsonResponse(seats_data, safe=False)

@csrf_exempt
@login_required
def hold(request):
    if request.method == 'POST':
        data = json.loads(request.body)

        save_hold(
            request.user.id,
            data.get("show"),
            data.get("seatList", [])
        )

        return JsonResponse(
            {"message": "Seats held successfully"},
            status=200
        )

@csrf_exempt
@login_required
def ticket(request):
    if request.method == 'POST':
        data = json.loads(request.body)

        current_show = Show.objects.get(pk=data.get("show"))

        seat_list = data.get("seatList", [])

        held = get_hold(request.user.id, current_show.id)
        if held is None or sorted(held) != sorted(seat_list):
            return JsonResponse(
                {"message": "Your seat reservation was lost. Please select seats again."},
                status=409
            )

        seats = json.loads(current_show.seats)

        for seat in data.get("seatList", []):
            row = seat[0]
            col = seat[1:]
            seats[row][col] = 'Occupied'

        current_show.seats = json.dumps(seats)
        current_show.save()

        Ticket.objects.create(
            user=request.user,
            seat=json.dumps({
                'seatList': seat_list
            }),
            show=current_show
        )

        pop_hold(request.user.id, current_show.id)

        return JsonResponse(
            {"message": "Ticket Created Successfully"},
            status=201
        )

@login_required
def allTickets(request):

    current_time = localtime().time()

    print(current_time)

    ticketsList = Ticket.objects.filter(user=request.user).order_by('-id')

    for ticket in ticketsList:
        ticket.seat = json.loads(ticket.seat)

    context = {
        'Tickets': ticketsList,
        'current_time': current_time,
    }

    return render(request, "movies/tickets.html", context)

def allMovies(request):
    return render(request, "movies/allMovies.html")

@login_required
def profile(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        city = request.POST.get("city")

        user = request.user

        if not username:
            messages.error(request, "Username cannot be empty.")
            return redirect(reverse("profile"))

        try:
            username_validator(username)
        except ValidationError:
            messages.error(request, "Invalid username.")
            return redirect(reverse("profile"))

        if User.objects.filter(username=username).exclude(pk=user.pk).exists():
            messages.error(request, "Username already taken.")
            return redirect(reverse("profile"))

        user.username = username
        user.email = email

        if city:
            try:
                user.city = City.objects.get(name=city)
            except City.DoesNotExist:
                messages.error(request, "Invalid city selected.")
                return redirect(reverse("profile"))

        try:
            user.save()
        except IntegrityError:
            messages.error(request, "Username already taken.")
            return redirect(reverse("profile"))

        messages.success(request, "Profile updated successfully.")
        return redirect(reverse("profile"))

    return render(request, "movies/profile.html", {"cities": City.objects.all()})

@login_required
def delete_ticket(request, ticketId):
    ticket = Ticket.objects.get(pk=ticketId)

    if ticket.user == request.user:
        ticket.delete()

    return HttpResponseRedirect(reverse("allTickets"))