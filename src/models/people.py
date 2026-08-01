"""
Person [Superclass]
- Customer [Subclass]
- Staff [Subclass]
"""


#Base class for anyone with account
class Person:
    def __init__(self, person_id, first_name, last_name, email):
        self.person_id = person_id
        self.first_name = first_name
        self.last_name = last_name
        self.email = email

    def full_name(self):
        return self.first_name + " " + self.last_name

    def role(self):
        # Subclasses override this method.
        raise NotImplementedError("Subclasses must define role()")

    def __str__(self):
        return "[" + str(self.person_id) + "] " + self.full_name() + " <" + self.email + ">"

#Someone who shops on the site
class Customer(Person):
    def __init__(self, person_id, first_name, last_name, email,
                 phone=None, city=None, state=None):
        # Call the superclass constructor first so the shared fields get set.
        super().__init__(person_id, first_name, last_name, email)
        self.phone = phone
        self.city = city
        self.state = state

    def role(self):
        return "Customer"

    def __str__(self):
        location = self.city if self.city else "no city on file"
        return "[" + str(self.person_id) + "] " + self.full_name() + " - " + location


#An employee where access restrictions depends on job title
class Staff(Person):
    def __init__(self, person_id, first_name, last_name, email, job_title):
        super().__init__(person_id, first_name, last_name, email)
        self.job_title = job_title

    def role(self):
        return "Staff - " + self.job_title.title()

    #Everyone who is a staff can add products and fix stock levels
    def can_manage_catalog(self):
        return True

    #Must be MANAGER or ADMIN to change prices or view reports
    def can_change_prices(self):
        return self.job_title in ("MANAGER", "ADMIN")

    def can_view_reports(self):
        return self.job_title in ("MANAGER", "ADMIN")

    def __str__(self):
        return "[" + str(self.person_id) + "] " + self.full_name() + " - " + self.job_title.title()
