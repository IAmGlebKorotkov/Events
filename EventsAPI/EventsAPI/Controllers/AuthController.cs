using EventsAPI.DTOs.Auth;
using EventsAPI.Services;
using EventsAPI.Services.Interfaces;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;

namespace EventsAPI.Controllers
{
    [ApiController]
    [Route("api/[controller]")]
    public class AuthController : ControllerBase
    {
        private readonly IAuthService _authService;
        private readonly JwtService _jwtService;

        public AuthController(IAuthService authService, JwtService jwtService)
        {
            _authService = authService;
            _jwtService = jwtService;
        }

        [HttpPost("login")]
        [AllowAnonymous]
        public async Task<IActionResult> Login([FromBody] LoginDto loginDto)
        {
            try
            {
                var result = await _authService.LoginAsync(loginDto);
                return Ok(result);
            }
            catch (Exception ex)
            {
                return BadRequest(new { message = ex.Message });
            }
        }

        [HttpPost("register")]
        [AllowAnonymous]
        public async Task<IActionResult> Register([FromBody] RegisterDto registerDto)
        {
            try
            {
                var result = await _authService.RegisterAsync(registerDto);
                return Ok(result);
            }
            catch (Exception ex)
            {
                return BadRequest(new { message = ex.Message });
            }
        }
        
        [HttpGet("profile")]
        [Authorize]
        public async Task<IActionResult> GetProfile()
        {
            try
            {
                var userEmail = JwtService.GetEmailFromClaims(HttpContext);
                Console.WriteLine($"Email from token: {userEmail}");
        
                if (string.IsNullOrEmpty(userEmail))
                {
                    return BadRequest(new { 
                        message = "Email not found in token",
                        isAuthenticated = HttpContext.User?.Identity?.IsAuthenticated
                    });
                }

                var userProfile = await _authService.GetProfileAsync(userEmail);
                return Ok(userProfile);
            }
            catch (Exception ex)
            {
                return BadRequest(new { 
                    message = ex.Message,
                    email = JwtService.GetEmailFromClaims(HttpContext)
                });
            }
        }

        [HttpPut("profile")]
        [Authorize]
        public async Task<IActionResult> UpdateProfile([FromBody] UpdateProfileDto updateProfileDto)
        {
            try
            {
                var userEmail = JwtService.GetEmailFromClaims(HttpContext);
                var result = await _authService.UpdateProfileAsync(userEmail, updateProfileDto);
                return Ok(result);
            }
            catch (Exception ex)
            {
                return BadRequest(new { message = ex.Message });
            }
        }
    }
}