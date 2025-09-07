using EventsAPI.Data;
using EventsAPI.DTOs.Companies;
using EventsAPI.Models;
using EventsAPI.Services.Interfaces;
using Microsoft.EntityFrameworkCore;

namespace EventsAPI.Services
{
    public class CompanyService : ICompanyService
    {
        private readonly ApplicationDbContext _context;
        private readonly IRoleService _roleService;

        public CompanyService(ApplicationDbContext context, IRoleService roleService)
        {
            _context = context;
            _roleService = roleService;
        }

        public async Task<CompanyDto> CreateCompanyAsync(CreateCompanyDto createCompanyDto)
        {

            if (await _context.Companies.AnyAsync(c => c.Name == createCompanyDto.Name))
            {
                throw new Exception("Компания с таким названием уже существует");
            }

            var company = new Company
            {
                Id = Guid.NewGuid(),
                Name = createCompanyDto.Name
            };

            _context.Companies.Add(company);
            await _context.SaveChangesAsync();

            return new CompanyDto
            {
                Id = company.Id,
                Name = company.Name,
            };
        }

        public async Task AssignManagerToCompanyAsync(Guid companyId, Guid managerId)
        {
            var manager = await _context.Users
                .FirstOrDefaultAsync(u => u.Id == managerId && u.Role == "Manager");

            if (manager == null)
            {
                throw new Exception("Менеджер не найден");
            }

            if (!manager.IsApproved)
            {
                throw new Exception("Менеджер не подтвержден");
            }

            var company = await _context.Companies.FindAsync(companyId);
            if (company == null)
            {
                throw new Exception("Компания не найдена");
            }
            
            manager.CompanyId = companyId;
            await _context.SaveChangesAsync();
        }

        public async Task<List<CompanyDto>> GetAllCompaniesAsync()
        {

            var companies = await _context.Companies
                .Include(c => c.Managers)
                .Include(c => c.Events)
                .Select(c => new CompanyDto
                {
                    Id = c.Id,
                    Name = c.Name,
                    ManagersCount = c.Managers.Count,
                    EventsCount = c.Events.Count,
                })
                .ToListAsync();

            return companies;
        }

        public async Task<CompanyDetailDto> GetCompanyDetailAsync(Guid companyId)
        {
            var company = await _context.Companies
                .Include(c => c.Managers)
                .Include(c => c.Events)
                .FirstOrDefaultAsync(c => c.Id == companyId);

            if (company == null)
            {
                throw new Exception("Компания не найдена");
            }

            return new CompanyDetailDto
            {
                Id = company.Id,
                Name = company.Name,
                Managers = company.Managers.Select(m => new ManagerDto
                {
                    Id = m.Id,
                    Name = m.Name,
                    Email = m.Email,
                    IsApproved = m.IsApproved,
                }).ToList(),
                Events = company.Events.Select(e => new EventDto
                {
                    Name = e.Name,
                    Description = e.Description,
                    DateTime = e.DateTime,
                    Location = e.Location,
                    RegistrationDeadline = e.RegistrationDeadline,
                    ManagerName = e.Manager.Name,
                    CompanyName = e.Company.Name,
                }).ToList()
            };
        }

        public async Task RemoveManagerFromCompanyAsync(Guid managerId)
        {
            var manager = await _context.Users
                .FirstOrDefaultAsync(u => u.Id == managerId && u.Role == "Manager");

            if (manager == null)
            {
                throw new Exception("Менеджер не найден");
            }
            
            manager.CompanyId = null;
            await _context.SaveChangesAsync();
        }
    }
}