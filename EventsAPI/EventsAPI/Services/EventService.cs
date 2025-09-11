using EventsAPI.Data;
using EventsAPI.DTOs.Events;
using EventsAPI.Models;
using EventsAPI.Services.Interfaces;
using Microsoft.EntityFrameworkCore;

namespace EventsAPI.Services
{
    public class EventService : IEventService
    {
        private readonly ApplicationDbContext _context;
        private readonly IRoleService _roleService;

        public EventService(ApplicationDbContext context, IRoleService roleService)
        {
            _context = context;
            _roleService = roleService;
        }

        public async Task<EventDto> CreateEventAsync(CreateEventDto createEventDto, string managerEmail)
        {
            if (!await _roleService.IsUserApproved(managerEmail))
            {
                throw new UnauthorizedAccessException("Пользоваться можно только подтврежденным пользователям");
            }
            
            if (!await _roleService.IsUserManager(managerEmail))
            {
                throw new UnauthorizedAccessException("Только менеджеры могут создавать события");
            }

            var manager = await _context.Users
                .Include(u => u.Company)
                .FirstOrDefaultAsync(u => u.Email == managerEmail && u.Role == "Manager");

            if (manager == null)
            {
                throw new Exception("Менеджер не найден");
            }

            if (manager.CompanyId == null)
            {
                throw new Exception("Менеджер не привязан к компании");
            }

            var eventEntity = new Event
            {
                Id = Guid.NewGuid(),
                Name = createEventDto.Name,
                Description = createEventDto.Description,
                DateTime = createEventDto.DateTime,
                Location = createEventDto.Location,
                RegistrationDeadline = createEventDto.RegistrationDeadline,
                CompanyId = manager.CompanyId.Value,
                ManagerId = manager.Id,
                GoogleCalendarEventId = null
            };

            _context.Events.Add(eventEntity);
            await _context.SaveChangesAsync();

            return new EventDto
            {
                Id = eventEntity.Id,
                Name = eventEntity.Name,
                Description = eventEntity.Description,
                DateTime = eventEntity.DateTime,
                Location = eventEntity.Location,
                RegistrationDeadline = eventEntity.RegistrationDeadline,
                CompanyId = eventEntity.CompanyId,
                CompanyName = manager.Company.Name,
                ManagerId = eventEntity.ManagerId,
                ManagerName = manager.Name
            };
        }

        public async Task<List<EventDetailDto>> GetCompanyEventsAsync(string managerEmail)
        {
            if (!await _roleService.IsUserManager(managerEmail))
            {
                throw new UnauthorizedAccessException("Только менеджеры могут просматривать свои события");
            }

            var manager = await _context.Users
                .FirstOrDefaultAsync(u => u.Email == managerEmail && u.Role == "Manager");

            if (manager == null || manager.CompanyId == null)
            {
                throw new Exception("Менеджер не привязан к компании");
            }

            var events = await _context.Events
                .Include(e => e.Company)
                .Include(e => e.Manager)
                .Include(e => e.Registrations)
                .ThenInclude(r => r.Student)
                .Where(e => e.CompanyId == manager.CompanyId && e.ManagerId == manager.Id) 
                .OrderByDescending(e => e.DateTime)
                .Select(e => new EventDetailDto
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
                    ManagerEmail = e.Manager.Email,
                    RegistrationsCount = e.Registrations.Count,
                    Participants = e.Registrations.Select(r => new EventParticipantDto
                    {
                        StudentId = r.Student.Id,
                        StudentName = r.Student.Name,
                        StudentEmail = r.Student.Email,
                        RegistrationDate = r.RegistrationDate,
                        IsApproved = r.Student.IsApproved
                    }).ToList()
                })
                .ToListAsync();

            return events;
        }

        public async Task<EventDetailDto> GetEventAsync(Guid eventId, string userEmail)
        {
            if (!await _roleService.IsUserApproved(userEmail))
            {
                throw new UnauthorizedAccessException("Пользоваться можно только подтврежденным пользователям");
            }
            
            var eventEntity = await _context.Events
                .Include(e => e.Company)
                .Include(e => e.Manager)
                .Include(e => e.Registrations)
                .ThenInclude(r => r.Student)
                .FirstOrDefaultAsync(e => e.Id == eventId);

            if (eventEntity == null)
            {
                throw new Exception("Событие не найдено");
            }

            var user = await _context.Users.FirstOrDefaultAsync(u => u.Email == userEmail);
            if (user == null)
            {
                throw new Exception("Пользователь не найден");
            }

            if (user.Role == "Manager" && eventEntity.CompanyId != user.CompanyId)
            {
                throw new UnauthorizedAccessException("Нет доступа к этому событию");
            }

            return new EventDetailDto
            {
                Id = eventEntity.Id,
                Name = eventEntity.Name,
                Description = eventEntity.Description,
                DateTime = eventEntity.DateTime,
                Location = eventEntity.Location,
                RegistrationDeadline = eventEntity.RegistrationDeadline,
                CompanyId = eventEntity.CompanyId,
                CompanyName = eventEntity.Company.Name,
                ManagerId = eventEntity.ManagerId,
                ManagerName = eventEntity.Manager.Name,
                ManagerEmail = eventEntity.Manager.Email,
                RegistrationsCount = eventEntity.Registrations.Count,
                AvailableSlots = 0, // Можно добавить логику для расчета доступных мест
                Participants = eventEntity.Registrations.Select(r => new EventParticipantDto
                {
                    StudentId = r.Student.Id,
                    StudentName = r.Student.Name,
                    StudentEmail = r.Student.Email,
                    RegistrationDate = r.RegistrationDate,
                    IsApproved = r.Student.IsApproved
                }).ToList()
            };
        }

        public async Task UpdateEventAsync(Guid eventId, UpdateEventDto updateEventDto, string managerEmail)
        {
            
            if (!await _roleService.IsUserApproved(managerEmail))
            {
                throw new UnauthorizedAccessException("Пользоваться можно только подтврежденным пользователям");
            }
            
            if (!await _roleService.IsUserManager(managerEmail))
            {
                throw new UnauthorizedAccessException("Только менеджеры могут обновлять события");
            }

            var eventEntity = await _context.Events
                .FirstOrDefaultAsync(e => e.Id == eventId);

            if (eventEntity == null)
            {
                throw new Exception("Событие не найдено");
            }

            var manager = await _context.Users
                .FirstOrDefaultAsync(u => u.Email == managerEmail && u.Role == "Manager");

            if (manager == null || eventEntity.ManagerId != manager.Id)
            {
                throw new UnauthorizedAccessException("Можно обновлять только свои события");
            }
            
            if (!string.IsNullOrEmpty(updateEventDto.Name))
                eventEntity.Name = updateEventDto.Name;

            if (updateEventDto.Description != null)
                eventEntity.Description = updateEventDto.Description;

            if (updateEventDto.DateTime.HasValue)
                eventEntity.DateTime = updateEventDto.DateTime.Value;

            if (!string.IsNullOrEmpty(updateEventDto.Location))
                eventEntity.Location = updateEventDto.Location;

            if (updateEventDto.RegistrationDeadline.HasValue)
                eventEntity.RegistrationDeadline = updateEventDto.RegistrationDeadline.Value;

            await _context.SaveChangesAsync();
        }

        public async Task DeleteEventAsync(Guid eventId, string managerEmail)
        {
            if (!await _roleService.IsUserApproved(managerEmail))
            {
                throw new UnauthorizedAccessException("Пользоваться можно только подтврежденным пользователям");
            }
            
            if (!await _roleService.IsUserManager(managerEmail))
            {
                throw new UnauthorizedAccessException("Только менеджеры могут удалять события");
            }

            var eventEntity = await _context.Events
                .FirstOrDefaultAsync(e => e.Id == eventId);

            if (eventEntity == null)
            {
                throw new Exception("Событие не найдено");
            }

            var manager = await _context.Users
                .FirstOrDefaultAsync(u => u.Email == managerEmail && u.Role == "Manager");

            if (manager == null || eventEntity.ManagerId != manager.Id)
            {
                throw new UnauthorizedAccessException("Можно удалять только свои события");
            }

            _context.Events.Remove(eventEntity);
            await _context.SaveChangesAsync();
        }
        
        public async Task<PaginatedEventsResponse> GetAllEventsWithParticipantsForDeaneryAsync(int pageNumber = 1, int pageSize = 10)
        {
            var query = _context.Events
                .Include(e => e.Company)
                .Include(e => e.Manager)
                .Include(e => e.Registrations)
                .ThenInclude(r => r.Student)
                .OrderByDescending(e => e.DateTime)
                .AsQueryable();

            var totalCount = await query.CountAsync();

            var events = await query
                .Skip((pageNumber - 1) * pageSize)
                .Take(pageSize)
                .Select(e => new EventDetailDto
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
                    ManagerEmail = e.Manager.Email,
                    RegistrationsCount = e.Registrations.Count,
                    Participants = e.Registrations.Select(r => new EventParticipantDto
                    {
                        StudentId = r.Student.Id,
                        StudentName = r.Student.Name,
                        StudentEmail = r.Student.Email,
                        RegistrationDate = r.RegistrationDate,
                        IsApproved = r.Student.IsApproved
                    }).ToList()
                })
                .ToListAsync();

            return new PaginatedEventsResponse
            {
                Events = events,
                TotalCount = totalCount,
                PageNumber = pageNumber,
                PageSize = pageSize
            };
        }
    }
}