

# Create your views here.
from django.http import HttpResponse, HttpResponseRedirect
from django.urls import reverse
from django.db.models import F
from django.views import generic

from .models import Choice, Question
from django.http import Http404

from django.shortcuts import get_object_or_404, render

class IndexView(generic.ListView):
    print("entro a indexview")
    template_name = "polls/index.html"
    print("paso 1")
    context_object_name = "latest_question_list"
    print("paso 2")
    def get_queryset(self):
        print("entro query set")
        """Return the last five published questions."""
        
    
        pregunta=Question.objects.order_by("-pub_date")[:5]
        while pregunta:
            
            break
        return Question.objects.order_by("-pub_date")[:5]

class DetailView(generic.DetailView):
    model = Question
    template_name = "polls/detail.html"

class ResultsView(generic.DetailView):
    model = Question
    template_name = "polls/results.html"



def vote(request, question_id):
    print("entro a vote")
    question = get_object_or_404(Question, pk=question_id)
    try:
        print("entro a try")
        selected_choice = question.choice_set.get(pk=request.POST["choice"])

    except (KeyError, Choice.DoesNotExist):
        # Redisplay the question voting form.
        print("entro a except")
        return render(
            request,
            "polls/detail.html",
            {
                "question": question,
                "error_message": "You didn't select a choice.",
            },
        )
    else:
        print("entro a else")
        selected_choice.votes = F("votes") + 1
        selected_choice.save()
        # Always return an HttpResponseRedirect after successfully dealing
        # with POST data. This prevents data from being posted twice if a
        # user hits the Back button.
        return HttpResponseRedirect(reverse("polls:results", args=(question.id,)))




# Leave the rest of the views (detail, results, vote) unchanged