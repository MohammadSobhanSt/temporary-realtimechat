from django.db import models
from django.contrib.auth.models import User
from autoslug import AutoSlugField


class Group(models.Model):
    name = models.CharField(max_length=50)
    slug = AutoSlugField(populate_from='name')
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    password = models.CharField(max_length=250, blank=True, null=True)


    def __str__(self):
        return f"{self.name} - {self.owner}"