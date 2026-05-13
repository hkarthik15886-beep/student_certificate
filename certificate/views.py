from django.shortcuts import render
from .forms import CertificateForm

from django.template.loader import get_template

from django.http import HttpResponse

from xhtml2pdf import pisa

from io import BytesIO

from django.core.mail import EmailMessage


def generate_certificate(request):

    if request.method == 'POST':

        form = CertificateForm(request.POST)

        if form.is_valid():

            student_name = form.cleaned_data['student_name']

            student_email = form.cleaned_data['student_email']

            course_name = form.cleaned_data['course_name']

            completion_date = form.cleaned_data['completion_date']

            # HTML Template
            template = get_template(
                'certificates/certificate.html'
            )

            html = template.render({
                'student_name': student_name,
                'course_name': course_name,
                'completion_date': completion_date
            })

            # PDF Generation
            result = BytesIO()

            pdf = pisa.pisaDocument(
                BytesIO(html.encode("UTF-8")),
                result
            )

            if not pdf.err:

                pdf_data = result.getvalue()

                # Send Email
                email = EmailMessage(
                    subject='Course Completion Certificate',

                    body=f'''
Hello {student_name},

Congratulations!

You have successfully completed
the course: {course_name}

Completion Date: {completion_date}
''',

                    from_email='your_email@gmail.com',

                    to=[student_email],
                )

                # Attach PDF
                email.attach(
                    'certificate.pdf',
                    pdf_data,
                    'application/pdf'
                )

                email.send()

                # Download PDF
                response = HttpResponse(
                    pdf_data,
                    content_type='application/pdf'
                )

                response[
                    'Content-Disposition'
                ] = 'attachment; filename="certificate.pdf"'

                return response

    else:

        form = CertificateForm()

    return render(
        request,
        'certificates/form.html',
        {'form': form}
    )