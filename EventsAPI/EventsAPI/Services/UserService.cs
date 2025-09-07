using EventsAPI.Data;
using EventsAPI.DTOs.Auth;
using EventsAPI.Models;
using EventsAPI.Services.Interfaces;
using Microsoft.EntityFrameworkCore;

namespace EventsAPI.Services
{
    public class UserService : IUserService
    {
        private readonly ApplicationDbContext _context;

        public UserService(ApplicationDbContext context)
        {
            _context = context;
        }

        public async Task<List<UserDto>> GetPendingUsersAsync()
        {
            var users = await _context.Users
                .Include(u => u.Company)
                .Where(u => !u.IsApproved && u.Role != "Deanery")
                .Select(u => new UserDto
                {
                    Id = u.Id,
                    Name = u.Name,
                    Email = u.Email,
                    Role = u.Role,
                    IsApproved = u.IsApproved,
                    TelegramId = u.TelegramId,
                    CompanyId = u.CompanyId,
                    CompanyName = u.Company != null ? u.Company.Name : null,
                    CreatedAt = u.CreatedAt
                })
                .ToListAsync();

            return users;
        }

        public async Task<List<UserDto>> GetAllUsersAsync()
        {
            var users = await _context.Users
                .Include(u => u.Company)
                .Select(u => new UserDto
                {
                    Id = u.Id,
                    Name = u.Name,
                    Email = u.Email,
                    Role = u.Role,
                    IsApproved = u.IsApproved,
                    TelegramId = u.TelegramId,
                    CompanyId = u.CompanyId,
                    CompanyName = u.Company != null ? u.Company.Name : null,
                    CreatedAt = u.CreatedAt
                })
                .ToListAsync();

            return users;
        }

        public async Task ApproveUserAsync(Guid userId)
        {
            var user = await _context.Users.FindAsync(userId);
            if (user == null)
            {
                throw new Exception("Пользователь не найден");
            }

            user.IsApproved = true;
            await _context.SaveChangesAsync();
        }

        public async Task RejectUserAsync(Guid userId)
        {
            var user = await _context.Users.FindAsync(userId);
            if (user == null)
            {
                throw new Exception("Пользователь не найден");
            }

            _context.Users.Remove(user);
            await _context.SaveChangesAsync();
        }

        public async Task<bool> IsUserDeanery(Guid userId)
        {
            var user = await _context.Users.FindAsync(userId);
            return user != null && user.Role == "Deanery";
        }
    }
}