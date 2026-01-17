from django.db import models


class Country(models.Model):
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=10, null=True, blank=True)

    def __str__(self):
        return self.name


class EducationRecord(models.Model):
    country = models.ForeignKey(Country, on_delete=models.CASCADE)
    year = models.IntegerField()
    no_education = models.FloatField(null=True, blank=True)
    some_education = models.FloatField(null=True, blank=True)

    class Meta:
        unique_together = ['country', 'year']

    def __str__(self):
        return f"{self.country.name} - {self.year}"