from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.forms import modelform_factory, DateInput, TimeInput, DateTimeInput
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Avg
from django.utils import timezone
from .models import Subject, Schedule, Task, Grade
SECTIONS = {'subjects':(Subject,['name'],'Дисципліни'),'schedule':(Schedule,['subject','date','start_time','end_time'],'Розклад'),'tasks':(Task,['subject','title','description','deadline','status'],'Завдання'),'grades':(Grade,['subject','value','date','comment'],'Оцінки')}
def register(request):
    form = UserCreationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save(); return redirect('login')
    return render(request,'form.html',{'form':form,'title':'Реєстрація'})
def owned(user, model):
    return model.objects.filter(**({'user':user} if model is Subject else {'subject__user':user}))
@login_required
def dashboard(request):
    tasks = owned(request.user,Task)
    return render(request,'dashboard.html',{'average':owned(request.user,Grade).aggregate(avg=Avg('value'))['avg'],'total':tasks.count(),'done':tasks.filter(status='done').count(),'overdue':tasks.filter(status='pending',deadline__lt=timezone.now()).count()})
@login_required
def section(request, kind, pk=None):
    if kind not in SECTIONS:
        from django.http import Http404
        raise Http404
    model, fields, title = SECTIONS[kind]
    qs = owned(request.user,model)
    obj = get_object_or_404(qs,pk=pk) if pk else None
    if request.method == 'POST' and request.POST.get('delete') and obj:
        obj.delete(); return redirect('section',kind=kind)
    Form = modelform_factory(model,fields=fields,widgets={'date':DateInput(attrs={'type':'date'}),'start_time':TimeInput(attrs={'type':'time'}),'end_time':TimeInput(attrs={'type':'time'}),'deadline':DateTimeInput(format='%Y-%m-%dT%H:%M',attrs={'type':'datetime-local'})})
    form = Form(request.POST or None,instance=obj)
    if 'subject' in form.fields: form.fields['subject'].queryset = owned(request.user,Subject)
    if request.method == 'POST' and form.is_valid():
        item = form.save(commit=False)
        if model is Subject:
            item.user = request.user
            if qs.filter(name=item.name).exclude(pk=item.pk).exists():
                form.add_error('name','Така дисципліна вже існує.')
        if not form.errors:
            item.save(); return redirect('section',kind=kind)
    rows = [(item.pk,[getattr(item,'get_'+f+'_display')() if hasattr(item,'get_'+f+'_display') else getattr(item,f) for f in fields]) for item in qs.order_by('pk')]
    return render(request,'section.html',{'form':form,'title':title,'kind':kind,'obj':obj,'rows':rows,'headers':[model._meta.get_field(f).verbose_name for f in fields]})
