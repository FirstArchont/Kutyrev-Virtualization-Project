from django.contrib.auth.models import AbstractUser
from django.utils.timezone import localtime
from django.db import models
from django.db.models.signals import post_delete
from datetime import date
import datetime as dt
import json

class City(models.Model):
    name = models.CharField(max_length=30)

    def __str__(self):
        return f"[{self.name}]"

class User(AbstractUser):
    city = models.ForeignKey(City, on_delete=models.CASCADE, null=True)
    pass

class Movie(models.Model):
    name = models.CharField(max_length=30)
    poster = models.ImageField(upload_to='posters/')
    about = models.CharField(max_length=500)

    def __str__(self):
        return f"{self.name}"


def emptyAllSeats():
    seat_rows = ['A', 'B', 'C', 'D', 'E', 'F', 'G']

    return {
        row: {str(seat_number): 'Vacant' for seat_number in range(1, 9)}
        for row in seat_rows
    }


def empty_all_seats_json():
    return json.dumps(emptyAllSeats())

HALL_TYPES = [
    ('2D', '2D'),
    ('3D', '3D'),
    ('4DX', '4DX'),
    ('IMAX', 'IMAX'),
]

class Show(models.Model):

    HOUR_CHOICES = [(dt.time(hour=x), f'{y}') for x,y in [
        (9, '9:00 AM'),
        (12, '12:00 PM'),
        (15, '3:00 PM'),
        (18, '6:00 PM'),
        (21, '9:00 PM')
    ]]

    movie = models.ForeignKey(Movie, on_delete=models.CASCADE)
    city = models.ForeignKey(City, on_delete=models.CASCADE)
    theatre_name = models.CharField(max_length=30)
    hall_name = models.CharField(max_length=30)
    hall_type = models.CharField(max_length=4, choices=HALL_TYPES)
    seats = models.TextField(default=empty_all_seats_json)
    date = models.DateField()
    time = models.TimeField(choices=HOUR_CHOICES)
    rate = models.IntegerField()

    def serialize(self):
        return {
            "id": self.id,
            "theatre": self.theatre_name,
            "hall": self.hall_name,
            "seats": json.loads(self.seats),
            "hall_type": self.hall_type,
            "date": self.date,
            "date_display": self.date.strftime('%d %b, %Y'),
            "today": date.today(),
            "time": self.time,
            "time_display": self.get_time_display(),
            "current_time": localtime().time(),
            "rate": self.rate
        }
    
    def __str__(self):
        return f"[{self.movie}] - [ {self.theatre_name} | {self.hall_name} | {self.get_time_display()} | {self.date.strftime('%d %B, %Y')} ]"

    class Meta:
        unique_together = ['theatre_name', 'hall_name', 'date', 'time']

    def is_past_due(self):
        now = localtime().replace(tzinfo=None)
        show_datetime = dt.datetime.combine(self.date, self.time)
        return show_datetime < now

    def is_upcoming(self):
        now = localtime().replace(tzinfo=None)
        show_datetime = dt.datetime.combine(self.date, self.time)
        return show_datetime >= now

    def is_same_day(self):
        return date.today() == self.date

    def is_days_ahead(self):
        return date.today() < self.date

class Ticket(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    seat = models.TextField()
    show = models.ForeignKey(Show, on_delete=models.CASCADE)

    def __str__(self):
        return f"[{self.user}] - {self.seat} - {self.show}"

    @property
    def cost(self):
        seat_data = self.seat
        if isinstance(seat_data, str):
            seat_data = json.loads(seat_data)
        return len(seat_data.get("seatList", [])) * self.show.rate

def deleteTicket(sender, instance, **kwargs):
    currentShow = Show.objects.get(pk=instance.show.id)
    currentShow.seats = json.dumps(emptyAllSeats())
    currentShow.save()

post_delete.connect(deleteTicket, sender=Ticket)