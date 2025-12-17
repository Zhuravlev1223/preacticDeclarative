"""
Management command to populate database with sample data for testing.

This command demonstrates declarative data creation using Django's ORM
rather than raw SQL inserts.
"""

from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import date, timedelta
from library.models import Author, Book, Reader, BookLoan


class Command(BaseCommand):
    help = 'Populate database with sample library data for testing and demonstration'

    def handle(self, *args, **options):
        self.stdout.write('Starting data population...')
        
        # Clear existing data (order matters due to foreign keys)
        BookLoan.objects.all().delete()
        Book.objects.all().delete()
        Author.objects.all().delete()
        Reader.objects.all().delete()
        
        # Create Authors using declarative approach
        self.stdout.write('Creating authors...')
        authors = self.create_authors()
        
        # Create Books using declarative approach
        self.stdout.write('Creating books...')
        books = self.create_books(authors)
        
        # Create Readers using declarative approach
        self.stdout.write('Creating readers...')
        readers = self.create_readers()
        
        # Create Book Loans using declarative approach
        self.stdout.write('Creating book loans...')
        self.create_loans(books, readers)
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully created sample data!')
        )
        
        # Display summary
        self.display_summary()
    
    def create_authors(self):
        """Create authors with declarative field definitions"""
        authors_data = [
            {
                'name': 'Лев Толстой',
                'country': 'Россия',
                'birth_date': date(1828, 9, 9),
                'email': 'tolstoy@example.com'
            },
            {
                'name': 'Фёдор Достоевский',
                'country': 'Россия',
                'birth_date': date(1821, 11, 11),
                'email': 'dostoevsky@example.com'
            },
            {
                'name': 'Антон Чехов',
                'country': 'Россия',
                'birth_date': date(1860, 1, 29),
                'email': 'chekhov@example.com'
            },
            {
                'name': 'Александр Пушкин',
                'country': 'Россия',
                'birth_date': date(1799, 6, 6),
                'email': 'pushkin@example.com'
            },
            {
                'name': 'Николай Гоголь',
                'country': 'Россия',
                'birth_date': date(1809, 3, 31),
                'email': 'gogol@example.com'
            },
            {
                'name': 'Марк Твен',
                'country': 'США',
                'birth_date': date(1835, 11, 30),
                'email': 'twain@example.com'
            },
            {
                'name': 'Уильям Шекспир',
                'country': 'Англия',
                'birth_date': date(1564, 4, 23),
                'email': 'shakespeare@example.com'
            },
            {
                'name': 'Джордж Оруэлл',
                'country': 'Англия',
                'birth_date': date(1903, 6, 25),
                'email': 'orwell@example.com'
            },
            {
                'name': 'Рэй Брэдбери',
                'country': 'США',
                'birth_date': date(1920, 8, 22),
                'email': 'bradbury@example.com'
            },
            {
                'name': 'Айзек Азимов',
                'country': 'США',
                'birth_date': date(1920, 1, 2),
                'email': 'asimov@example.com'
            }
        ]
        
        authors = []
        for author_data in authors_data:
            author = Author.objects.create(**author_data)
            authors.append(author)
            self.stdout.write(f'  Created author: {author.name}')
        
        return authors
    
    def create_books(self, authors):
        """Create books with declarative relationships"""
        books_data = [
            # Лев Толстой
            {
                'title': 'Война и мир',
                'isbn': '978-5-17-123456-7',
                'publication_year': 1869,
                'pages': 1225,
                'author': authors[0],
                'genre': 'FIC',
                'description': 'Роман-эпопея, описывающий русское общество в эпоху войн против Наполеона'
            },
            {
                'title': 'Анна Каренина',
                'isbn': '978-5-17-123457-4',
                'publication_year': 1877,
                'pages': 864,
                'author': authors[0],
                'genre': 'FIC',
                'description': 'Роман о трагической любви Анны Карениной и графа Вронского'
            },
            {
                'title': 'Воскресение',
                'isbn': '978-5-17-123458-1',
                'publication_year': 1899,
                'pages': 592,
                'author': authors[0],
                'genre': 'FIC',
                'description': 'Социальный роман о суде и тюрьме, нравственном возрождении'
            },
            
            # Фёдор Достоевский
            {
                'title': 'Преступление и наказание',
                'isbn': '978-5-17-123459-8',
                'publication_year': 1866,
                'pages': 671,
                'author': authors[1],
                'genre': 'FIC',
                'description': 'Психологический роман о студенте Родионе Раскольникове'
            },
            {
                'title': 'Идиот',
                'isbn': '978-5-17-123460-4',
                'publication_year': 1869,
                'pages': 623,
                'author': authors[1],
                'genre': 'FIC',
                'description': 'Роман о «положительно прекрасном человеке» князе Мышкине'
            },
            {
                'title': 'Братья Карамазовы',
                'isbn': '978-5-17-123461-1',
                'publication_year': 1880,
                'pages': 796,
                'author': authors[1],
                'genre': 'FIC',
                'description': 'Последний роман Достоевского о семье Карамазовых'
            },
            
            # Антон Чехов
            {
                'title': 'Вишнёвый сад',
                'isbn': '978-5-17-123462-8',
                'publication_year': 1904,
                'pages': 98,
                'author': authors[2],
                'genre': 'FIC',
                'description': 'Пьеса в четырёх действиях о гибели дворянской усадьбы'
            },
            {
                'title': 'Дядя Ваня',
                'isbn': '978-5-17-123463-5',
                'publication_year': 1897,
                'pages': 87,
                'author': authors[2],
                'genre': 'FIC',
                'description': 'Пьеса о провинциальной жизни и нереализованных возможностях'
            },
            {
                'title': 'Три сестры',
                'isbn': '978-5-17-123464-2',
                'publication_year': 1901,
                'pages': 134,
                'author': authors[2],
                'genre': 'FIC',
                'description': 'Пьеса о мечтах и реальности провинциальной интеллигенции'
            },
            
            # Александр Пушкин
            {
                'title': 'Евгений Онегин',
                'isbn': '978-5-17-123465-9',
                'publication_year': 1833,
                'pages': 224,
                'author': authors[3],
                'genre': 'POE',
                'description': 'Роман в стихах о жизни русского дворянства'
            },
            {
                'title': 'Капитанская дочка',
                'isbn': '978-5-17-123466-6',
                'publication_year': 1836,
                'pages': 186,
                'author': authors[3],
                'genre': 'FIC',
                'description': 'Историческая повесть о Пугачёвском восстании'
            },
            
            # Николай Гоголь
            {
                'title': 'Мёртвые души',
                'isbn': '978-5-17-123467-3',
                'publication_year': 1842,
                'pages': 352,
                'author': authors[4],
                'genre': 'FIC',
                'description': 'Поэма о похождениях Чичикова'
            },
            {
                'title': 'Ревизор',
                'isbn': '978-5-17-123468-0',
                'publication_year': 1836,
                'pages': 95,
                'author': authors[4],
                'genre': 'FIC',
                'description': 'Комедия о городском начальстве и ревизоре'
            },
            
            # Зарубежная литература
            {
                'title': 'Приключения Тома Сойера',
                'isbn': '978-5-17-123469-7',
                'publication_year': 1876,
                'pages': 234,
                'author': authors[5],
                'genre': 'CHI',
                'description': 'Приключенческая книга о детстве'
            },
            {
                'title': 'Гамлет',
                'isbn': '978-5-17-123470-3',
                'publication_year': 1601,
                'pages': 156,
                'author': authors[6],
                'genre': 'POE',
                'description': 'Трагедия о принце Гамлете'
            },
            {
                'title': '1984',
                'isbn': '978-5-17-123471-0',
                'publication_year': 1949,
                'pages': 328,
                'author': authors[7],
                'genre': 'FIC',
                'description': 'Антиутопический роман о тоталитарном обществе'
            },
            {
                'title': '451 градус по Фаренгейту',
                'isbn': '978-5-17-123472-7',
                'publication_year': 1953,
                'pages': 267,
                'author': authors[8],
                'genre': 'SCI',
                'description': 'Научно-фантастический роман о будущем'
            },
            {
                'title': 'Я, робот',
                'isbn': '978-5-17-123473-4',
                'publication_year': 1950,
                'pages': 298,
                'author': authors[9],
                'genre': 'SCI',
                'description': 'Сборник рассказов о роботах'
            },
            
            # Современные технические книги
            {
                'title': 'Python для начинающих',
                'isbn': '978-5-17-123474-1',
                'publication_year': 2020,
                'pages': 432,
                'author': authors[2],
                'genre': 'TEC',
                'description': 'Полное руководство по изучению Python'
            },
            {
                'title': 'Django в действии',
                'isbn': '978-5-17-123475-8',
                'publication_year': 2021,
                'pages': 567,
                'author': authors[2],
                'genre': 'TEC',
                'description': 'Практическое руководство по Django'
            },
            {
                'title': 'Искусственный интеллект: современный подход',
                'isbn': '978-5-17-123476-5',
                'publication_year': 2022,
                'pages': 893,
                'author': authors[9],
                'genre': 'SCI',
                'description': 'Учебник по искусственному интеллекту'
            }
        ]
        
        books = []
        for book_data in books_data:
            book = Book.objects.create(**book_data)
            books.append(book)
            self.stdout.write(f'  Created book: {book.title}')
        
        return books
    
    def create_readers(self):
        """Create readers with declarative field definitions"""
        readers_data = [
            {
                'name': 'Иван Петров',
                'email': 'ivan.petrov@example.com',
                'phone': '+7-999-123-45-67',
                'address': 'Москва, ул. Тверская, д. 1, кв. 10'
            },
            {
                'name': 'Мария Сидорова',
                'email': 'maria.sidorova@example.com',
                'phone': '+7-999-234-56-78',
                'address': 'СПб, Невский проспект, д. 28, кв. 5'
            },
            {
                'name': 'Александр Козлов',
                'email': 'alex.kozlov@example.com',
                'phone': '+7-999-345-67-89',
                'address': 'Екатеринбург, ул. Ленина, д. 15, кв. 23'
            },
            {
                'name': 'Елена Васильева',
                'email': 'elena.vasileva@example.com',
                'phone': '+7-999-456-78-90',
                'address': 'Новосибирск, ул. Красный проспект, д. 45, кв. 12'
            },
            {
                'name': 'Дмитрий Смирнов',
                'email': 'dmitry.smirnov@example.com',
                'phone': '+7-999-567-89-01',
                'address': 'Казань, ул. Баумана, д. 78, кв. 34'
            },
            {
                'name': 'Ольга Новикова',
                'email': 'olga.novikova@example.com',
                'phone': '+7-999-678-90-12',
                'address': 'Нижний Новгород, ул. Большая Покровская, д. 12, кв. 7'
            },
            {
                'name': 'Павел Орлов',
                'email': 'pavel.orlov@example.com',
                'phone': '+7-999-789-01-23',
                'address': 'Челябинск, ул. Ленина, д. 23, кв. 56'
            },
            {
                'name': 'Анна Морозова',
                'email': 'anna.morozova@example.com',
                'phone': '+7-999-890-12-34',
                'address': 'Омск, ул. Ленина, д. 12, кв. 89'
            },
            {
                'name': 'Сергей Волков',
                'email': 'sergey.volkov@example.com',
                'phone': '+7-999-901-23-45',
                'address': 'Самара, ул. Ленинградская, д. 34, кв. 67'
            },
            {
                'name': 'Татьяна Попова',
                'email': 'tanya.popova@example.com',
                'phone': '+7-999-012-34-56',
                'address': 'Ростов-на-Дону, ул. Большая Садовая, д. 56, кв. 78'
            }
        ]
        
        readers = []
        for reader_data in readers_data:
            reader = Reader.objects.create(**reader_data)
            readers.append(reader)
            self.stdout.write(f'  Created reader: {reader.name}')
        
        return readers
    

    def create_loans(self, books, readers):
        """Create book loans using declarative methods"""
        now = timezone.now()
        
        # Create various types of loans
        loans_data = [
            # Active loans (not returned)
            {
                'book': books[0],  # Война и мир
                'reader': readers[0],  # Иван Петров
                'due_date': now + timedelta(days=7),
                'notes': 'Классическая литература'
            },
            {
                'book': books[6],  # Вишнёвый сад
                'reader': readers[1],  # Мария Сидорова
                'due_date': now + timedelta(days=14),
                'notes': 'Театральная литература'
            },
            
            # Returned loans (create with past due dates)
            {
                'book': books[2],  # Воскресение
                'reader': readers[3],  # Елена Васильева
                'due_date': now - timedelta(days=30),
                'return_date': now - timedelta(days=25),
                'notes': 'Возвращена вовремя'
            },
            {
                'book': books[4],  # Идиот
                'reader': readers[4],  # Дмитрий Смирнов
                'due_date': now - timedelta(days=20),
                'return_date': now - timedelta(days=15),
                'notes': 'Возвращена с опозданием на 5 дней'
            },
            
            # More recent loans
            {
                'book': books[17],  # 1984
                'reader': readers[5],  # Ольга Новикова
                'due_date': now + timedelta(days=10),
                'notes': 'Антиутопия'
            },
            {
                'book': books[18],  # 451 градус по Фаренгейту
                'reader': readers[6],  # Павел Орлов
                'due_date': now + timedelta(days=21),
                'notes': 'Научная фантастика'
            },
            {
                'book': books[19],  # Я, робот
                'reader': readers[7],  # Анна Морозова
                'due_date': now + timedelta(days=3),
                'notes': 'Робототехника'
            },
            
            # Technical books (modern)
            {
                'book': books[20],  # Искусственный интеллект: современный подход
                'reader': readers[8],  # Сергей Волков
                'due_date': now + timedelta(days=28),
                'notes': 'Изучение ИИ'
            },

            {
                'book': books[20],  # Python для начинающих
                'reader': readers[9],  # Татьяна Попова
                'due_date': now + timedelta(days=35),
                'notes': 'Изучение программирования'
            }
        ]
        

        # First create all loans with valid data
        loans = []
        for loan_data in loans_data:
            # For returned loans, we need to set loan_date in the past
            if loan_data.get('return_date'):
                # Create returned loans with past dates
                loan = BookLoan.objects.create(
                    book=loan_data['book'],
                    reader=loan_data['reader'],
                    loan_date=loan_data['return_date'] - timedelta(days=5),  # 5 days before return
                    due_date=loan_data['due_date'],
                    return_date=loan_data['return_date'],
                    notes=loan_data['notes']
                )
            else:
                # Create active loans normally
                loan = BookLoan.objects.create(**loan_data)
            
            loans.append(loan)
            
            # For returned loans, mark as returned using declarative method
            if loan.return_date:
                loan.mark_returned()
            
            status = "Возвращена" if loan.return_date else "Активна"
            self.stdout.write(f'  Created loan: {loan.book.title} -> {loan.reader.name} ({status})')
        
        # Now create overdue loans separately (after main loans are created)
        self.create_overdue_loans(books, readers, now)
    
    def create_overdue_loans(self, books, readers, now):
        """Create overdue loans as a separate step to avoid constraint issues"""
        self.stdout.write('  Creating overdue loans...')
        
        # Create overdue loans
        overdue_data = [
            {
                'book': books[1],  # Анна Каренина
                'reader': readers[2],  # Александр Козлов
                'due_date': now - timedelta(days=5),
                'notes': 'Просрочена на 5 дней'
            },
            {
                'book': books[3],  # Преступление и наказание
                'reader': readers[0],  # Иван Петров
                'due_date': now - timedelta(days=2),
                'notes': 'Просрочена на 2 дня'
            },
            {
                'book': books[9],  # Евгений Онегин
                'reader': readers[1],  # Мария Сидорова
                'due_date': now - timedelta(days=10),
                'notes': 'Просрочена на 10 дней'
            }
        ]
        
        for loan_data in overdue_data:
            loan = BookLoan.objects.create(**loan_data)
            status = "Просрочена" if loan.is_overdue else "Активна"
            self.stdout.write(f'  Created overdue loan: {loan.book.title} -> {loan.reader.name} ({status})')
    
    def display_summary(self):
        """Display summary of created data"""
        self.stdout.write('\n=== Data Summary ===')
        
        # Count objects
        authors_count = Author.objects.count()
        books_count = Book.objects.count()
        readers_count = Reader.objects.count()
        loans_count = BookLoan.objects.count()
        active_loans = BookLoan.objects.filter(return_date__isnull=True).count()
        overdue_loans = BookLoan.objects.filter(
            return_date__isnull=True,
            due_date__lt=timezone.now()
        ).count()
        
        self.stdout.write(f'Authors: {authors_count}')
        self.stdout.write(f'Books: {books_count}')
        self.stdout.write(f'Readers: {readers_count}')
        self.stdout.write(f'Total loans: {loans_count}')
        self.stdout.write(f'Active loans: {active_loans}')
        self.stdout.write(f'Overdue loans: {overdue_loans}')
        
        # Show some statistics
        self.stdout.write('\n=== Sample Queries ===')
        
        # Books published after 2010
        recent_books = Book.objects.filter(publication_year__gt=2010)
        self.stdout.write(f'Books published after 2010: {recent_books.count()}')
        
        # Authors with most books
        from django.db.models import Count
        top_author = Author.objects.annotate(
            books_count=Count('books')
        ).order_by('-books_count').first()
        
        if top_author:
            self.stdout.write(f'Author with most books: {top_author.name} ({top_author.books_count} books)')
        
        # Most popular genre
        popular_genre = Book.objects.values('genre').annotate(
            count=Count('id')
        ).order_by('-count').first()
        
        if popular_genre:
            genre_display = dict(Book._meta.get_field('genre').choices)[popular_genre['genre']]
            self.stdout.write(f'Most popular genre: {genre_display} ({popular_genre["count"]} books)')
        
        self.stdout.write(
            self.style.SUCCESS('\nSample data created successfully!')
        )
