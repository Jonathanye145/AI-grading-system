from rest_framework import generics, status
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import Submission
from .serializers import SubmissionSerializer
from django.db.models import Count

class SubmissionDetail(generics.RetrieveUpdateAPIView):
    serializer_class = SubmissionSerializer
    def set_ordered_combinations(self):
        combinations = list(Submission.objects.values('sample_id', 'pattern_id').annotate(
            case_count=Count('id')
        ).order_by('sample_id', 'pattern_id'))
        self.request.session['combinations'] = combinations
        self.request.session['current_index'] = 0
        self.request.session.save()

    def get_queryset(self):
        raise NotImplementedError("get_queryset() should not be accessed directly!")

    def get_submission_id(self, sample_id, pattern_id):
        return Submission.objects.filter(sample_id=sample_id, pattern_id=pattern_id).first().id

    def navigation_available(self, current_index):
        combinations = self.request.session['combinations']
        return {
            'next_available': current_index < len(combinations) - 1,
            'prev_available': current_index > 0
        }
    def get_object(self):
        # Extract data from session
        if 'current_index' not in self.request.session:
            self.set_ordered_combinations()
        current_combination = self.request.session['combinations'][self.request.session['current_index']]
        sample_id = current_combination['sample_id']
        pattern_id = current_combination['pattern_id']

        submission_id = self.get_submission_id(sample_id, pattern_id)
        return get_object_or_404(Submission, id=submission_id)

    def fetch_submission_data(self):
        submission = self.get_object()
        current_combination = self.request.session['combinations'][self.request.session['current_index']]
        
        navigation_flags = self.navigation_available(self.request.session['current_index'])
        case_count = current_combination.get('case_count', 'N/A')

        return {
            'submission': SubmissionSerializer(submission).data,
            'current_sample_id': submission.sample_id,
            'current_pattern_id': submission.pattern_id,
            'case_count': case_count,
            **navigation_flags
        }


    def get(self, request, *args, **kwargs):
        if not 'combinations' in request.session:
            self.set_ordered_combinations()
        return Response(self.fetch_submission_data())

    def post(self, request, *args, **kwargs):
        action = request.data.get('action')
        if action is None:
            return Response({'error': 'Action must be specified for POST requests'}, status=status.HTTP_400_BAD_REQUEST)

        # The following logic is for navigation actions (next, prev, select)
        if action in ['next', 'prev']:
            step = 1 if action == 'next' else -1
            current_index = request.session['current_index'] + step
            if 0 <= current_index < len(request.session['combinations']):
                request.session['current_index'] = current_index
                request.session.save()
            else:
                error_msg = 'Already at the last submission.' if step == 1 else 'Already at the first submission.'
                return Response({'error': error_msg}, status=status.HTTP_400_BAD_REQUEST)

        elif action == 'select':
            desired_sample_id = request.data.get('sample_id')
            desired_pattern_id = request.data.get('pattern_id')
            try:
                desired_index = next(i for i, comb in enumerate(request.session['combinations']) 
                                     if comb['sample_id'] == desired_sample_id and comb['pattern_id'] == desired_pattern_id)
                request.session['current_index'] = desired_index
                request.session.save()
            except StopIteration:
                return Response({'error': 'Desired combination not found'}, status=status.HTTP_404_NOT_FOUND)

        else:
            return Response({'error': 'Invalid action'}, status=status.HTTP_400_BAD_REQUEST)

        return Response(self.fetch_submission_data())
    def put(self, request, *args, **kwargs):
        return self.update(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data)
        if serializer.is_valid():
            # First update the current instance
            updated_instance = serializer.save()

            # Propagate the deduction and comment to other submissions with the same combination
            same_combination_submissions = Submission.objects.filter(
                sample_id=instance.sample_id, 
                pattern_id=instance.pattern_id
            ).exclude(id=instance.id)  # Excluding the current instance
            same_combination_submissions.update(
                deduction=serializer.validated_data['deduction'],
                comment=serializer.validated_data['comment']
            )
            
            # Return updated data
            updated_data = {
                'comment': updated_instance.comment,
                'deduction': updated_instance.deduction,
            }
            return Response(updated_data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
