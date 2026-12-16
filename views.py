from django.shortcuts import get_object_or_404, redirect, render
from .models import Course, Enrollment, Question, Choice, Submission


def extract_answers(request):
    submitted_answers = []
    for key in request.POST:
        if key.startswith('choice'):
            value = request.POST.getlist(key)
            for item in value:
                submitted_answers.append(int(item))
    return submitted_answers


def submit(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    user = request.user
    enrollment = Enrollment.objects.get(user=user, course=course)
    submission = Submission.objects.create(enrollment=enrollment)
    choices = extract_answers(request)
    submission.choices.set(choices)
    submission.save()
    return redirect(
        'onlinecourse:show_exam_result',
        course_id=course.id,
        submission_id=submission.id,
    )


def show_exam_result(request, course_id, submission_id):
    context = {}
    course = get_object_or_404(Course, pk=course_id)
    submission = get_object_or_404(Submission, pk=submission_id)
    selected_ids = list(submission.choices.values_list('id', flat=True))

    total_score = 0
    max_score = 0
    for question in course.question_set.all():
        max_score += question.grade
        if question.is_get_score(selected_ids):
            total_score += question.grade

    grade_percentage = int((total_score / max_score) * 100) if max_score > 0 else 0

    context['course'] = course
    context['selected_ids'] = selected_ids
    context['grade'] = grade_percentage
    context['score'] = total_score
    context['max_score'] = max_score
    return render(request, 'onlinecourse/exam_result_bootstrap.html', context)
