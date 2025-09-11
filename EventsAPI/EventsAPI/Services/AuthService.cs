using EventsAPI.Data;
using EventsAPI.DTOs.Auth;
using EventsAPI.Models;
using EventsAPI.Services.Interfaces;
using Microsoft.EntityFrameworkCore;
using System.Security.Cryptography;
using System.Text;

namespace EventsAPI.Services
{
    public class AuthService : IAuthService
    {
        private readonly ApplicationDbContext _context;
        private readonly JwtService _jwtService;

        public AuthService(ApplicationDbContext context, JwtService jwtService)
        {
            _context = context;
            _jwtService = jwtService;
        }

        public async Task<LoginResponseDto> LoginAsync(LoginDto loginDto)
        {
            var user = await _context.Users
                .Include(u => u.Company)
                .FirstOrDefaultAsync(u => u.Email == loginDto.Email);

            if (user == null || !VerifyPassword(loginDto.Password, user.PasswordHash))
            {
                throw new Exception("Неверный email или пароль");
            }

            var token = _jwtService.GenerateToken(user.Email);
            
            return new LoginResponseDto
            {
                Token = token,
                RequiresApproval = !user.IsApproved && user.Role != "Deanery"
            };
        }
        
        public async Task<bool> LogoutAsync(string token)
        {
            try
            {
                if (string.IsNullOrEmpty(token))
                {
                    return false;
                }
        
                await _jwtService.AddToBlacklistAsync(token);
                return true;
            }
            catch (Exception ex)
            {
                Console.WriteLine($"Logout error: {ex.Message}");
                return false;
            }
        }

        public async Task<LoginResponseDto> RegisterAsync(RegisterDto registerDto)
        {
            if (await _context.Users.AnyAsync(u => u.Email == registerDto.Email))
            {
                throw new Exception("Пользователь с таким email уже существует");
            }

            if (registerDto.Role != "Student" && registerDto.Role != "Manager")
            {
                throw new Exception("Недопустимая роль пользователя");
            }

            Guid? companyId = null;
            if (registerDto.Role == "Manager")
            {
                if (string.IsNullOrWhiteSpace(registerDto.CompanyName))
                {
                    throw new Exception("Для роли Manager необходимо указать компанию");
                }

                var company = await _context.Companies
                    .FirstOrDefaultAsync(c => c.Name == registerDto.CompanyName);

                if (company == null)
                {
                    throw new Exception("Компания с таким названием не существует");
                }

                companyId = company.Id;
            }

            var user = new User
            {
                Id = Guid.NewGuid(), 
                Name = registerDto.Name,
                Email = registerDto.Email,
                PasswordHash = HashPassword(registerDto.Password),
                Role = registerDto.Role,
                IsApproved = false,
                TelegramId = registerDto.TelegramId,
                CompanyId = companyId
            };

            _context.Users.Add(user);
            await _context.SaveChangesAsync();

            var token = _jwtService.GenerateToken(user.Email);
            
            return new LoginResponseDto
            {
                Token = token,
                RequiresApproval = !user.IsApproved && user.Role != "Deanery"
            };
        }
        
        public async Task<UserDto> GetProfileAsync(string email)
        {
            var user = await _context.Users
                .Include(u => u.Company)
                .FirstOrDefaultAsync(u => u.Email == email);

            if (user == null)
            {
                throw new Exception("Пользователь не найден");
            }

            return new UserDto
            {
                Id = user.Id,
                Name = user.Name,
                Email = user.Email,
                Role = user.Role,
                IsApproved = user.IsApproved,
                TelegramId = user.TelegramId,
                CompanyId = user.CompanyId,
                CompanyName = user.Company?.Name,
                CreatedAt = user.CreatedAt
            };
        }

        public async Task<LoginResponseDto> UpdateProfileAsync(string email, UpdateProfileDto updateProfileDto)
        {
            var user = await _context.Users
                .Include(u => u.Company)
                .FirstOrDefaultAsync(u => u.Email == email);

            if (user == null)
            {
                throw new Exception("Пользователь не найден");
            }

            if (!string.IsNullOrEmpty(updateProfileDto.Email) && updateProfileDto.Email != user.Email)
            {
                if (await _context.Users.AnyAsync(u => u.Email == updateProfileDto.Email))
                {
                    throw new Exception("Пользователь с таким email уже существует");
                }
                user.Email = updateProfileDto.Email;
            }

            if (!string.IsNullOrEmpty(updateProfileDto.Name))
                user.Name = updateProfileDto.Name;

            if (!string.IsNullOrEmpty(updateProfileDto.Password))
                user.PasswordHash = HashPassword(updateProfileDto.Password);

            if (!string.IsNullOrEmpty(updateProfileDto.Role))
            {
                if (updateProfileDto.Role != "Student" && updateProfileDto.Role != "Manager")
                {
                    throw new Exception("Недопустимая роль пользователя");
                }
                user.Role = updateProfileDto.Role;
            }

            if (updateProfileDto.TelegramId != null)
                user.TelegramId = updateProfileDto.TelegramId;

            if (!string.IsNullOrEmpty(updateProfileDto.Email) || 
                !string.IsNullOrEmpty(updateProfileDto.Role) ||
                !string.IsNullOrEmpty(updateProfileDto.Password))
            {
                user.IsApproved = false;
            }

            await _context.SaveChangesAsync();

            var token = _jwtService.GenerateToken(user.Email);

            var userDto = new UserDto
            {
                Name = user.Name,
                Email = user.Email,
                Role = user.Role,
                IsApproved = user.IsApproved,
                TelegramId = user.TelegramId
            };

            return new LoginResponseDto
            {
                Token = token,
                User = userDto,
                RequiresApproval = !user.IsApproved && user.Role != "Deanery"
            };
        }

        private string HashPassword(string password)
        {
            using (var sha256 = SHA256.Create())
            {
                var hashedBytes = sha256.ComputeHash(Encoding.UTF8.GetBytes(password));
                return Convert.ToBase64String(hashedBytes);
            }
        }

        private bool VerifyPassword(string password, string storedHash)
        {
            var hash = HashPassword(password);
            return hash == storedHash;
        }
    }
}