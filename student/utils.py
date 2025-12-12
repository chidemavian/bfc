# Author: Abraham Yusuf <bb6xt@yahoo.com>
# Date: 3/28/12
# Time: 11:59 PM

import os
# from xlwt import Workbook, easyxf
# from xhtml2pdf import pisa
# from datetime import datetime
# from django.conf import settings
# from django.http import HttpResponse
# from django.template import Context
# from django.template.loader import get_template
# from django.utils.html import escape
from student.models import *
from academics.models import *
from setup.models import *


try:
    import cStringIO as StringIO
except:
    import StringIO

class UnsupportedMediaPathException(Exception): pass

def fetch_resources(uri):
    """
    Callback to allow xhtml2pdf/reportlab to retrieve Images,Stylesheets, etc.
    `uri` is the href attribute from the html link element.
    `rel` gives a relative path, but it's not used here.

    """
    if uri.startswith(settings.MEDIA_URL):
        path = os.path.join(settings.MEDIA_ROOT,
            uri.replace(settings.MEDIA_URL, ""))
    elif uri.startswith(settings.STATIC_URL):
        path = os.path.join(settings.STATIC_ROOT,
            uri.replace(settings.STATIC_URL, ""))
    else:
        # if relative path is used tries to prefix path with static root
        # if this does not yield a file, tries prefixing with media root
        # if this fails too raise exception
        path = os.path.join(settings.STATIC_ROOT,
            uri.replace(settings.STATIC_URL, ""))

        if not os.path.isfile(path):
            path = os.path.join(settings.MEDIA_ROOT,
                uri.replace(settings.MEDIA_URL, ""))

            if not os.path.isfile(path):
                raise UnsupportedMediaPathException(
                    'media urls must start with %s or %s' % (
                        settings.MEDIA_ROOT, settings.STATIC_ROOT))
    return path


def render_to_pdf(template_src, context_dict):
    """Function to render html template into a pdf file"""
    template = get_template(template_src)
    context = Context(context_dict)
    html = template.render(context)
    result = StringIO.StringIO()

    pdf = pisa.pisaDocument(StringIO.StringIO(html.encode("UTF-8")),
        dest=result,
        encoding='UTF-8',
        link_callback=fetch_resources)
    if not pdf.err:
        response = HttpResponse(result.getvalue(),
            mimetype='application/pdf')
        response['Content-Disposition'] = 'attachment; filename=report.pdf'

        return response

    return HttpResponse('We had some errors<pre>%s</pre>' % escape(html))

def render_to_xls(context_dict):
    """Function to output data in a queryset to MS Excel"""

    students_list, title, school = context_dict.get('students_list'), context_dict.get('report_title'), context_dict.get('school')

    style0 = easyxf('font: name Times New Roman, colour blue, bold on')
    style1 = easyxf('',num_format_str='D-MMM-YY')

    wb = Workbook()
    ws = wb.add_sheet()
    ws.write(0, 0, school.name, style0)
    ws.write(1, 0, school.address, style0)
    ws.write(1, 0, school.website, style0)
    ws.write(3, 0, title, style0)
    ws.write(3, 4, datetime.now(), style1)

    if 'withdraw' in title.lower():
        field_names = ['S/N', 'Name', 'Admission No', 'Reason', 'Date']
    else:
        field_names = ['S/N', 'Name', 'Sex', 'Admission No', 'Class', 'Arm', 'House']

    for i in len(field_names):
        ws.write(5, i, field_names[i], style0)

    row, counter = 6, 1
    for student in students_list:
        if 'withdraw' in title.lower():
            ws.write(row, 0, counter)
            ws.write(row, 1, student.fullname)
            ws.write(row, 2, student.admissionno)
            ws.write(row, 3, student.withdrawal__reason)
            ws.write(row, 4, student.withdrawal__date_withdrawn, style1)
        else:
            ws.write(row, 0, counter)
            ws.write(row, 1, student.fullname)
            ws.write(row, 2, student.sex)
            ws.write(row, 3, student.admissionno)
            ws.write(row, 4, student.admitted_class)
            ws.write(row, 5, student.admitted_arm)
            ws.write(row, 6, student.house)

        row += 1; counter += 1

    xls = StringIO.StringIO()
    wb.save(xls)
    response = HttpResponse(xls.getvalue(), mimetype='application/vnd.ms-excel')
    response['Content-Disposition'] = 'attachment; filename=report.xls'

    return response


def add_subjects_for_selected():
    terrm=['First','Second','Third']

    session='2024/2025'

    admissionno =['']


    subject = ['']

    for m in admissionno :
        k =Student.objects.filter(admitted_session= session,  admissionno=m, gone =0)

        if k.count() ==1:
            k=k.get()

            if k.admitted_arm == 'COMMERCIAL':
                kat= 'Commercial'
            elif k.admitted_arm == 'SCIENCE':
                kat = 'Science'
            elif k.admitted_arm == 'ART':
                kat = 'Art'



            for tt in terrm:
                vg = StudentAcademicRecord.objects.get(student=k,term = tt)


                for sbj in subject:
                    try:
                        nb = Subject.objects.get(category=kat,subject=sbj)
                    except:
                        g={'student':vg.student.fullname,'dept':kat,'class':vg.klass}
                        return g
                    ss = SubjectScore.objects.filter(term=tt,subject=sbj,academic_rec=vg)

                    if ss.count()==0:
                        SubjectScore(academic_rec = vg,
                          subject = sbj,
                          num = nb.num,
                          klass = k.admitted_class,
                          session = session,
                          arm = k.admitted_arm,
                          term = tt).save()


    return 'ok'

def rename_subject():
    terrm=['First','Second','Third']

    session='2024/2025'


    klass=['SS 1','SS 2', 'SS 3']

    subject = 'ENGLISH'

    subject2 = 'ENGLISH LANGUAGE'

    for kk in klass:

        gh =Student.objects.filter(admitted_session=session, admitted_class=kk,gone =0)

        for student in gh:

            for term in terrm:
                co = StudentAcademicRecord.objects.get(session=session,student=student, term = term)
                sj = SubjectScore.objects.filter(academic_rec=co,term=term,subject= subject).update(subject=subject2)


    return 'ok'

def delete_subjects_for_selected():
    session='2024/202'
    terrm=['First','Second','Third']

    admissionno =[]


    subject = []
    for m in admissionno :
        k =Student.objects.filter(admitted_session= session, admissionno=m, gone =0)

        if k.count() ==1:
            k=k.get()
            for term in terrm:
                vg = StudentAcademicRecord.objects.get(student=k,term = term)

                for sbj in subject:
                    ss = SubjectScore.objects.filter(academic_rec=vg,subject=sbj)
                    ss.delete()

        else:
            mm=0
    return 'ok'

def add_subject_whole_stream(): #add subject

    session=''
    terrm=[]
    klass=[]
    subject=''

    for kk in klass:
        gh =Student.objects.filter(admitted_session=session, admitted_class=kk,gone =0)

        for student in gh:

            arm=student.admitted_arm

            if arm=='ART':
                category='Art'
            elif arm=='COMMERCIAL':
                category='Commercial'
            elif arm == 'SCIENCE':
                category='Science'
            else:
                category='JS'


            rem=Subject.objects.get(category=category,subject=subject)
            n=rem.num


            for term in terrm:
                co = StudentAcademicRecord.objects.get(session=session,student=student, term = term)
                sj = SubjectScore.objects.filter(academic_rec=co,term=term,subject= subject)

                if sj.count() == 0:
                    SubjectScore(academic_rec = co,
                        subject = subject,
                        num = n,
                        klass = kk,
                        session = session,
                        arm = arm,
                        term = term).save()


    return 'ok'



def add_subject_whole_classroom(): #add subject

    session='2024/202'
    # terrm=['First','Second','Third']
    klass=['']
    arm=''

    subject=''

    for kk in klass:
        gh =Student.objects.filter(admitted_session=session, admitted_class=kk, admitted_arm=arm,gone =0)


        for student in gh:

                if arm=='ART':
                  category='Art'
                elif arm=='COMMERCIAL':
                  category='Commercial'
                elif arm == 'SCIENCE':
                  category='Science'
                else:
                  category='JS'


                rem=Subject.objects.get(category=category,subject=subject)
                n=rem.num



                for term in terrm:
                    co = StudentAcademicRecord.objects.get(session=session,student=student, term = term)
                    sj = SubjectScore.objects.filter(academic_rec=co,term=term,subject= subject)

                    if sj.count() == 0:
                        SubjectScore(academic_rec = co,
                            subject = subject,
                            num = n,
                            klass = kk,
                            session = session,
                            arm = arm,
                            term = term).save()


    return 'ok'





def change_department():
    session=''
    terrm=['']
    moving_to= ''
    subclass=''

    admissionno =[]


    for m in admissionno :

        k =Student.objects.filter(admitted_session= session,  admissionno=m, gone =0)

        if k.count() ==1:

            k=k.get()
            kls = k.admitted_class[:2]


            gh = Subject.objects.filter(category=subclass, klass=kls)
            subject_pool= [str(b.subject) for b in gh]



            for term in terrm:

                vg = StudentAcademicRecord.objects.get(student=k,term = term)
                jk=SubjectScore.objects.filter(academic_rec=vg,term = term)
                student_subject= sorted([str(b.subject) for b in jk])

                adding=[]

                for p in jk:
                    if p.subject not in subject_pool:
                        p.delete()



                for q in subject_pool:
                    if q not in student_subject:
                        adding.append(q)

                for ubb in adding:
                    db = jk.filter(subject=ubb)

                    if db.count() ==0:
                        SubjectScore(academic_rec=vg,
                          subject=ubb,
                          subject_group='ALL',
                          num=gh.get(subject=ubb).num,
                          term=term,
                          session=session,
                          klass=k.admitted_class,
                          arm= moving_to).save()

                jk.update(arm=moving_to)


            k.subclass=subclass
            k.admitted_arm=moving_to
            k.save()

        else:
            q=0
            v=0
            g=0


    return 'ok'




def generate_admisdsionno(session):
    currr = session.split('/')[0]
    dd = []
    if Student.objects.filter(admitted_session=session).count() == 0 :
        stdno = 0
    else:
        sdata = Student.objects.filter(admitted_session = session)
        for j in sdata:
            sno = j.admissionno
            curr = sno.split('/')[1]
            currb= int(curr)
            dd.append(currb)
        dd.sort(reverse= True)
        stdno = dd[0]
    stnno = int(stdno)
    stnno1 = stnno + 1
    tday = datetime.date.today()
    ty = tday.year
    typ = str(ty)
    tyy = typ[2:]

    k = random.randint(0,9)
    y = random.randint(0,9)
    x = random.randint(0,9)
    z = random.randint(0,9)
    a = random.randint(0,9)

    pin =  str(k) + str(y) + str(x) + str(z)+ str(a)

    if Student.objects.filter(admitted_session=currse,gone=0).count() == 0 :
        data = 1
    else:
        data = Student.objects.filter(admitted_session = state,gone=0).count()
        data +=  1
    # kk = '%s/%s/%s/%s'%(A,B,C,pin)
    reg = 'CBSS/%s/%.4d/%s'%(currr[2:], data,pin)
    return pin



