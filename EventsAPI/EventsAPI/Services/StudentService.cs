using EventsAPI.Data;
using EventsAPI.DTOs.Events;
using EventsAPI.Models;
using EventsAPI.Services.Interfaces;
using Microsoft.EntityFrameworkCore;

namespace EventsAPI.Services
{
    public class StudentService : IStudentService
    {
        private readonly ApplicationDbContext _context;
        private readonly IRoleService _roleService;

        public StudentService(ApplicationDbContext context, IRoleService roleService)
        {
            _context = context;
            _roleService = roleService;
        }

        public async Task<List<EventDto>> GetAllEventsAsync(string studentEmail)
        {
            if (!await _roleService.IsUserApproved(studentEmail))
            {
                throw new UnauthorizedAccessException("Пользоваться можно только подтврежденным пользователям");
            }
            
            if (!await _roleService.IsUserStudent(studentEmail))
            {
                throw new UnauthorizedAccessException("Только студенты могут просматривать события");
            }

            var events = await _context.Events
                .Include(e => e.Company)
                .Include(e => e.Manager)
                .Where(e => e.RegistrationDeadline > DateTime.UtcNow) 
                .Select(e => new EventDto
                {
                    Id = e.Id,
                    Name = e.Name,
                    Description = e.Description,
                    DateTime = e.DateTime,
                    Location = e.Location,
                    RegistrationDeadline = e.RegistrationDeadline,
                    CompanyId = e.CompanyId,
                    CompanyName = e.Company.Name,
                    ManagerId = e.ManagerId,
                    ManagerName = e.Manager.Name,
                    RegistrationsCount = e.Registrations.Count
                })
                .ToListAsync();

            return events;
        }

        public async Task RegisterForEventAsync(Guid eventId, string studentEmail)
        {
            if (!await _roleService.IsUserApproved(studentEmail))
            {
                throw new UnauthorizedAccessException("Пользоваться можно только подтврежденным пользователям");
            }
            
            if (!await _roleService.IsUserStudent(studentEmail))
            {
                throw new UnauthorizedAccessException("Только студенты могут регистрироваться на события");
            }

            var student = await _context.Users.FirstOrDefaultAsync(u => u.Email == studentEmail && u.Role == "Student");
            if (student == null)
            {
                throw new Exception("Студент не найден");
            }

            var eventEntity = await _context.Events
                .FirstOrDefaultAsync(e => e.Id == eventId);

            if (eventEntity == null)
            {
                throw new Exception("Событие не найдено");
            }

            if (eventEntity.RegistrationDeadline < DateTime.UtcNow)
            {
                throw new Exception("Дедлайн регистрации прошел");
            }

            // Проверяем не зарегистрирован ли уже
            var existingRegistration = await _context.EventRegistrations
                .FirstOrDefaultAsync(er => er.EventId == eventId && er.StudentId == student.Id);

            if (existingRegistration != null)
            {
                throw new Exception("Студент уже зарегистрирован на это событие");
            }

            var registration = new EventRegistration
            {
                Id = Guid.NewGuid(),
                EventId = eventId,
                StudentId = student.Id,
                RegistrationDate = DateTime.UtcNow
            };

            _context.EventRegistrations.Add(registration);
            await _context.SaveChangesAsync();
        }

        public async Task CancelRegistrationAsync(Guid eventId, string studentEmail)
        {
            if (!await _roleService.IsUserApproved(studentEmail))
            {
                throw new UnauthorizedAccessException("Пользоваться можно только подтврежденным пользователям");
            }
            
            if (!await _roleService.IsUserStudent(studentEmail))
            {
                throw new UnauthorizedAccessException("Только студенты могут отменять регистрацию");
            }

            var student = await _context.Users.FirstOrDefaultAsync(u => u.Email == studentEmail && u.Role == "Student");
            if (student == null)
            {
                throw new Exception("Студент не найден");
            }

            var eventEntity = await _context.Events.FirstOrDefaultAsync(e => e.Id == eventId);
            if (eventEntity == null)
            {
                throw new Exception("Событие не найдено");
            }

            if (eventEntity.RegistrationDeadline < DateTime.UtcNow)
            {
                throw new Exception("Дедлайн регистрации прошел, отмена невозможна");
            }

            var registration = await _context.EventRegistrations
                .FirstOrDefaultAsync(er => er.EventId == eventId && er.StudentId == student.Id);

            if (registration == null)
            {
                throw new Exception("Регистрация не найдена");
            }

            _context.EventRegistrations.Remove(registration);
            await _context.SaveChangesAsync();
        }

        public async Task<List<EventDto>> GetRegisteredEventsAsync(string studentEmail)
        {
            if (!await _roleService.IsUserApproved(studentEmail))
            {
                throw new UnauthorizedAccessException("Пользоваться можно только подтврежденным пользователям");
            }
            
            if (!await _roleService.IsUserStudent(studentEmail))
            {
                throw new UnauthorizedAccessException("Только студенты могут просматривать свои регистрации");
            }

            var student = await _context.Users.FirstOrDefaultAsync(u => u.Email == studentEmail && u.Role == "Student");
            if (student == null)
            {
                throw new Exception("Студент не найден");
            }

            var events = await _context.EventRegistrations
                .Where(er => er.StudentId == student.Id)
                .Include(er => er.Event)
                .ThenInclude(e => e.Company)
                .Include(er => er.Event.Manager)
                .Select(er => new EventDto
                {
                    Id = er.Event.Id,
                    Name = er.Event.Name,
                    Description = er.Event.Description,
                    DateTime = er.Event.DateTime,
                    Location = er.Event.Location,
                    RegistrationDeadline = er.Event.RegistrationDeadline,
                    CompanyId = er.Event.CompanyId,
                    CompanyName = er.Event.Company.Name,
                    ManagerId = er.Event.ManagerId,
                    ManagerName = er.Event.Manager.Name,
                    RegistrationsCount = er.Event.Registrations.Count,
                    RegistrationDate = er.RegistrationDate
                })
                .ToListAsync();

            return events;
        }

        public async Task<List<EventDto>> GetAvailableEventsAsync(string studentEmail)
        {
            if (!await _roleService.IsUserApproved(studentEmail))
            {
                throw new UnauthorizedAccessException("Пользоваться можно только подтврежденным пользователям");
            }
            
            if (!await _roleService.IsUserStudent(studentEmail))
            {
                throw new UnauthorizedAccessException("Только студенты могут просматривать доступные события");
            }

            var student = await _context.Users.FirstOrDefaultAsync(u => u.Email == studentEmail && u.Role == "Student");
            if (student == null)
            {
                throw new Exception("Студент не найден");
            }

            // События на которые студент еще не зарегистрирован и дедлайн не прошел
            var events = await _context.Events
                .Include(e => e.Company)
                .Include(e => e.Manager)
                .Where(e => e.RegistrationDeadline > DateTime.UtcNow &&
                           !e.Registrations.Any(er => er.StudentId == student.Id))
                .Select(e => new EventDto
                {
                    Id = e.Id,
                    Name = e.Name,
                    Description = e.Description,
                    DateTime = e.DateTime,
                    Location = e.Location,
                    RegistrationDeadline = e.RegistrationDeadline,
                    CompanyId = e.CompanyId,
                    CompanyName = e.Company.Name,
                    ManagerId = e.ManagerId,
                    ManagerName = e.Manager.Name,
                    RegistrationsCount = e.Registrations.Count
                })
                .ToListAsync();

            return events;
        }
    }
}