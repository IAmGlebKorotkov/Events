using Microsoft.IdentityModel.Tokens;
using System.IdentityModel.Tokens.Jwt;
using System.Security.Claims;
using System.Text;
using EventsAPI.Data;
using EventsAPI.Models;
using Microsoft.EntityFrameworkCore;

namespace EventsAPI.Services
{
    public class JwtService
    {
        private readonly IConfiguration _configuration;
        private readonly ApplicationDbContext _context;

        public JwtService(IConfiguration configuration, ApplicationDbContext context)
        {
            _configuration = configuration;
            _context = context;
        }

        public string GenerateToken(string email)
        {
            var claims = new[]
            {
                new Claim("email", email) 
            };

            var key = new SymmetricSecurityKey(Encoding.UTF8.GetBytes(_configuration["Jwt:Key"]));
            var creds = new SigningCredentials(key, SecurityAlgorithms.HmacSha256);

            var token = new JwtSecurityToken(
                issuer: _configuration["Jwt:Issuer"],
                audience: _configuration["Jwt:Audience"],
                claims: claims,
                expires: DateTime.Now.AddHours(8),
                signingCredentials: creds);

            return new JwtSecurityTokenHandler().WriteToken(token);
        }

        public static string GetEmailFromClaims(HttpContext context)
        {
            try
            {
                if (context.User?.Identity?.IsAuthenticated != true)
                {
                    return null;
                }
                
                var token = context.Request.Headers["Authorization"].FirstOrDefault()?.Split(" ").Last();

                var email = context.User.FindFirst("email")?.Value
                            ?? context.User.FindFirst(ClaimTypes.Email)?.Value
                            ?? context.User.FindFirst("http://schemas.xmlsoap.org/ws/2005/05/identity/claims/emailaddress")?.Value;

                return email;
            }
            catch (Exception ex)
            {
                Console.WriteLine($"Error in GetEmailFromClaims: {ex.Message}");
                return null;
            }
        }
        
        public async Task<bool> AddToBlacklistAsync(string token)
        {
            try
            {
                var existingToken = await _context.InvalidTokens
                    .FirstOrDefaultAsync(it => it.Token == token);
                
                if (existingToken != null)
                {
                    return true;
                }

                DateTime expirationDate;
                try
                {
                    var tokenHandler = new JwtSecurityTokenHandler();
                    if (tokenHandler.CanReadToken(token))
                    {
                        var jwtToken = tokenHandler.ReadJwtToken(token);
                        var expClaim = jwtToken.Claims.FirstOrDefault(c => c.Type == "exp")?.Value;
                        
                        if (expClaim != null && long.TryParse(expClaim, out long expUnixTime))
                        {
                            expirationDate = DateTimeOffset.FromUnixTimeSeconds(expUnixTime).UtcDateTime;
                        }
                        else
                        {
                            expirationDate = DateTime.UtcNow.AddHours(8);
                        }
                    }
                    else
                    {
                        expirationDate = DateTime.UtcNow.AddHours(8);
                    }
                }
                catch
                {
                    expirationDate = DateTime.UtcNow.AddHours(8);
                }

                var invalidToken = new InvalidToken
                {
                    Id = Guid.NewGuid(),
                    Token = token,
                    ExpirationDate = expirationDate
                };

                _context.InvalidTokens.Add(invalidToken);
                await _context.SaveChangesAsync();
                
                return true;
            }
            catch (Exception ex)
            {
                Console.WriteLine($"Error adding token to blacklist: {ex.Message}");
                return false;
            }
        }
        
         public async Task<bool> IsTokenValidAsync(string token)
        {
            try
            {
                var isInvalid = await _context.InvalidTokens
                    .AnyAsync(it => it.Token == token && it.ExpirationDate > DateTime.UtcNow);
                
                return !isInvalid;
            }
            catch (Exception ex)
            {
                Console.WriteLine($"Error checking token validity: {ex.Message}");
                return true; // В случае ошибки считаем токен валидным
            }
        }
    }
}