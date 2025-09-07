using EventsAPI.Data;
using EventsAPI.Services.Interfaces;
using Microsoft.EntityFrameworkCore;

namespace EventsAPI.Services
{
    public class RoleService : IRoleService
    {
        private readonly ApplicationDbContext _context;

        public RoleService(ApplicationDbContext context)
        {
            _context = context;
        }

        public async Task<bool> IsUserDeanery(string email)
        {
            var user = await _context.Users.FirstOrDefaultAsync(u => u.Email == email);
            return user != null && user.Role == "Deanery" && user.IsApproved;
        }

        public async Task<bool> IsUserManager(string email)
        {
            var user = await _context.Users.FirstOrDefaultAsync(u => u.Email == email);
            return user != null && (user.Role == "Manager" || user.Role == "Deanery") && user.IsApproved;
        }

        public async Task<bool> IsUserStudent(string email)
        {
            var user = await _context.Users.FirstOrDefaultAsync(u => u.Email == email);
            return user != null && (user.Role == "Student" || user.Role == "Manager" || user.Role == "Deanery") && user.IsApproved;
        }

        public async Task<bool> IsUserApproved(string email)
        {
            var user = await _context.Users.FirstOrDefaultAsync(u => u.Email == email);
            return user != null && user.IsApproved;
        }

        public async Task<string> GetUserRole(string email)
        {
            var user = await _context.Users.FirstOrDefaultAsync(u => u.Email == email);
            return user?.Role;
        }
    }
}