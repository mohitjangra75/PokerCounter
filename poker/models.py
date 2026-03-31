from django.db import models

RATE_CHOICES = [50, 100, 150, 200, 250]


class Player(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class Session(models.Model):
    date = models.DateField()

    class Meta:
        ordering = ['-date']

    @property
    def net_total(self):
        return sum(s.total for s in self.stats.all())

    @property
    def is_balanced(self):
        return self.net_total == 0

    def __str__(self):
        return f"Session on {self.date}"


class PlayerSessionStats(models.Model):
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name='stats')
    session = models.ForeignKey(Session, on_delete=models.CASCADE, related_name='stats')
    hands_50 = models.IntegerField(default=0)
    hands_100 = models.IntegerField(default=0)
    hands_150 = models.IntegerField(default=0)
    hands_200 = models.IntegerField(default=0)
    hands_250 = models.IntegerField(default=0)

    class Meta:
        unique_together = ('player', 'session')

    @property
    def total(self):
        return (
            self.hands_50 * 50
            + self.hands_100 * 100
            + self.hands_150 * 150
            + self.hands_200 * 200
            + self.hands_250 * 250
        )

    def __str__(self):
        return f"{self.player.name} - {self.session.date}"
