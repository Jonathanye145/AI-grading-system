from rest_framework import serializers
from .models import Submission

class SubmissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Submission
        fields = ('sample_code', 'student_code', 'sample_output', 'student_output', 'comment', 'deduction')
        read_only_fields = ('sample_code', 'student_code', 'sample_output', 'student_output')