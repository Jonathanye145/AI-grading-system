from django.db import models

class Submission(models.Model):
    student_id = models.IntegerField()
    sample_id = models.IntegerField(null=True, blank=True)
    sample_code = models.TextField(null=True, blank=True)
    student_code = models.TextField(null=True, blank=True)
    student_output = models.TextField(null=True, blank=True)
    sample_output = models.TextField(null=True, blank=True)
    comment = models.TextField(null=True, blank=True)
    deduction = models.FloatField(null=True, blank=True)
    code_hash = models.CharField(max_length=255, null=True, blank=True)
    pattern_id = models.IntegerField(null=True, blank=True)
    class Meta:
        db_table = 'submissions'
