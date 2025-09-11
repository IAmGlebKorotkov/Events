using EventsAPI.DTOs.Auth;

namespace EventsAPI.Services.Interfaces
{
    public interface IAuthService
    {
        Task<LoginResponseDto> LoginAsync(LoginDto loginDto);
        Task<LoginResponseDto> RegisterAsync(RegisterDto registerDto);
        Task<LoginResponseDto> UpdateProfileAsync(string email, UpdateProfileDto updateProfileDto); 
        Task<UserDto> GetProfileAsync(string email); 
        Task<bool> LogoutAsync(string email);
    }
}